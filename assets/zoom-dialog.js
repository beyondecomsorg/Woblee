import { Component } from '@theme/component';
import {
  supportsViewTransitions,
  startViewTransition,
  onAnimationEnd,
  prefersReducedMotion,
  debounce,
  preloadImage,
  isLowPowerDevice,
  isMobileBreakpoint,
} from '@theme/utilities';
import { scrollIntoView } from '@theme/scrolling';
import { ZoomMediaSelectedEvent } from '@theme/events';
import { DialogCloseEvent } from '@theme/dialog';
/**
 * A custom element that renders a zoom dialog.
 *
 * @typedef {object} Refs
 * @property {HTMLDialogElement} dialog - The dialog element.
 * @property {HTMLElement[]} media - The media elements.
 * @property {HTMLElement} thumbnails - The thumbnails elements.
 *
 * @extends Component<Refs>
 */
export class ZoomDialog extends Component {
  requiredRefs = ['dialog', 'media', 'thumbnails'];

  #highResImagesLoaded = /** @type {Set<string>} */ (new Set());

  connectedCallback() {
    super.connectedCallback();
    this.refs.dialog.addEventListener('scroll', this.handleScroll);
    this.refs.thumbnails?.addEventListener('click', this.#onThumbnailClick);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this.refs.dialog.removeEventListener('scroll', this.handleScroll);
    this.refs.thumbnails?.removeEventListener('click', this.#onThumbnailClick);
  }

  /**
   * Returns visible media items in DOM order (respecting variant filtering).
   * @returns {HTMLElement[]}
   */
  #getVisibleMedia() {
    const gallery = this.querySelector('.dialog-zoomed-gallery');
    const items = gallery ? Array.from(gallery.children) : this.refs.media;
    return /** @type {HTMLElement[]} */ (
      items.filter((el) => el instanceof HTMLElement && !el.hasAttribute('hidden') && el.style.display !== 'none')
    );
  }

  /**
   * Returns visible thumbnail buttons in DOM order (respecting variant filtering).
   * @returns {HTMLElement[]}
   */
  #getVisibleThumbnails() {
    if (!this.refs.thumbnails) return [];
    return /** @type {HTMLElement[]} */ (
      Array.from(this.refs.thumbnails.querySelectorAll('.dialog-thumbnails-list__thumbnail')).filter(
        (el) => el instanceof HTMLElement && !el.hasAttribute('hidden') && el.style.display !== 'none'
      )
    );
  }

  /**
   * Handles clicks on any thumbnail button via event delegation.
   * @param {MouseEvent} event
   */
  #onThumbnailClick = (event) => {
    const target = event.target instanceof Element ? event.target.closest('.dialog-thumbnails-list__thumbnail') : null;
    if (!target || !(target instanceof HTMLElement)) return;

    event.preventDefault();
    event.stopPropagation();

    const behavior = prefersReducedMotion() ? 'instant' : 'smooth';
    const mediaId = target.getAttribute('data-media-id');
    if (mediaId) {
      this.selectThumbnailByMediaId(mediaId, { behavior });
      return;
    }

    const visibleThumbs = this.#getVisibleThumbnails();
    const index = visibleThumbs.indexOf(target);
    if (index !== -1) {
      this.selectThumbnail(index, { behavior });
    }
  };

  /**
   * Opens the zoom dialog.
   *
   * @param {number} index - The index of the media to zoom.
   * @param {PointerEvent} event - The pointer event.
   */
  async open(index, event) {
    event.preventDefault();

    const { dialog } = this.refs;
    if (dialog.open) return;

    const sourceImage = event.target instanceof Element ? event.target.closest('li,slideshow-slide,[data-media-id]') : null;
    const sourceMediaId = sourceImage?.getAttribute('data-media-id');

    const visibleMedia = this.#getVisibleMedia();

    let resolvedIndex = sourceMediaId
      ? visibleMedia.findIndex((el) => el.getAttribute('data-media-id') === sourceMediaId)
      : -1;
    if (resolvedIndex === -1) {
      resolvedIndex = Math.max(0, Math.min(index, visibleMedia.length - 1));
    }

    const targetImage = visibleMedia[resolvedIndex];
    const open = () => {
      dialog.showModal();

      if (this.#getVisibleThumbnails().length) {
        this.selectThumbnail(resolvedIndex, { behavior: 'instant' });
      } else if (targetImage) {
        this.#scrollToMedia(targetImage, 'instant');
        this.loadHighResolutionImage(targetImage);
      }
    };

    if (isMobileBreakpoint() || !supportsViewTransitions() || isLowPowerDevice() || !sourceImage || !targetImage) {
      return open();
    }

    const itemTransitionName = `gallery-item-open`;
    sourceImage.style.setProperty('view-transition-name', itemTransitionName);

    const focalPoint = sourceImage.dataset.focalPoint;
    if (focalPoint) {
      document.documentElement.style.setProperty('--gallery-media-focal-point', focalPoint);
    }

    await startViewTransition(() => {
      open();
      sourceImage.style.removeProperty('view-transition-name');
      targetImage.style.setProperty('view-transition-name', itemTransitionName);
    });

    document.documentElement.style.removeProperty('--gallery-media-focal-point');
    targetImage.style.removeProperty('view-transition-name');
  }

  /**
   * @param {HTMLElement} media
   * @param {ScrollBehavior} behavior
   */
  #scrollToMedia(media, behavior) {
    const gallery = isMobileBreakpoint() ? this.querySelector('.dialog-zoomed-gallery') : null;
    scrollIntoView(media, { ancestor: gallery ?? undefined, behavior });
  }

  /**
   * Loads a high-resolution image for a specific media container
   * @param {HTMLElement} mediaContainer - The media container element
   */
  loadHighResolutionImage(mediaContainer) {
    if (!mediaContainer.classList.contains('product-media-container--image')) return false;

    const image = mediaContainer.querySelector('img.product-media__image');
    if (!image || !(image instanceof HTMLImageElement)) return false;

    const highResolutionUrl = image.getAttribute('data_max_resolution');
    if (!highResolutionUrl || this.#highResImagesLoaded.has(highResolutionUrl)) return false;

    preloadImage(highResolutionUrl);

    const newImage = new Image();
    newImage.className = image.className;
    newImage.alt = image.alt;
    newImage.setAttribute('data_max_resolution', highResolutionUrl);
    newImage.setAttribute('ref', 'image');

    // When the high-resolution image loads, replace the existing image
    newImage.onload = () => {
      image.replaceWith(newImage);
      this.#highResImagesLoaded.add(highResolutionUrl);
    };

    newImage.src = highResolutionUrl;
  }

  /**
   * Handles the scroll event of the dialog, which is used to update the active thumbnail when the corresponding image is visible in the main view.
   * @param {Event} event - The scroll event.
   */
  handleScroll = debounce(async () => {
    const visibleMedia = this.#getVisibleMedia();
    const visibleThumbs = this.#getVisibleThumbnails();
    if (!visibleMedia.length) return;

    const mostVisibleElement = await getMostVisibleElement(visibleMedia);
    const activeIndex = visibleMedia.indexOf(mostVisibleElement);
    const activeMediaId = mostVisibleElement?.getAttribute('data-media-id');

    const targetThumbnail = (activeMediaId
      ? visibleThumbs.find((btn) => btn.getAttribute('data-media-id') === activeMediaId)
      : null) || visibleThumbs[activeIndex];

    if (!targetThumbnail) return;

    visibleThumbs.forEach((button) => {
      button.setAttribute('aria-selected', `${button === targetThumbnail}`);
    });

    this.loadHighResolutionImage(mostVisibleElement);
    this.dispatchEvent(new ZoomMediaSelectedEvent(Math.max(0, activeIndex)));
  }, 50);

  /**
   * Closes the zoom dialog.
   */
  async close() {
    const { dialog } = this.refs;
    const visibleMedia = this.#getVisibleMedia();

    if (isMobileBreakpoint() || !supportsViewTransitions() || isLowPowerDevice() || !visibleMedia.length) {
      return this.closeDialog();
    }

    // Find the most visible image using IntersectionObserver
    const mostVisibleElement = await getMostVisibleElement(visibleMedia);

    // Get the index and set up transition
    const activeIndex = visibleMedia.indexOf(mostVisibleElement);
    const itemTransitionName = `gallery-item-close`;

    const mediaGallery = /** @type {import('./media-gallery').MediaGallery | undefined} */ (
      this.closest('media-gallery')
    );

    const slideshowActive = mediaGallery?.presentation === 'carousel';

    const slide = slideshowActive ? mediaGallery.slideshow?.slides?.[activeIndex] : mediaGallery?.media?.[activeIndex];

    if (!slide) return this.closeDialog();
    const focalPoint = slide.dataset.focalPoint;
    if (focalPoint) {
      document.documentElement.style.setProperty('--gallery-media-focal-point', focalPoint);
    }

    dialog.classList.add('dialog--closed');

    await onAnimationEnd(this.refs.thumbnails);

    mostVisibleElement.style.setProperty('view-transition-name', itemTransitionName);

    await startViewTransition(() => {
      mostVisibleElement.style.removeProperty('view-transition-name');
      slide.style.setProperty('view-transition-name', itemTransitionName);
      this.closeDialog();
    });

    slide.style.removeProperty('view-transition-name');
    dialog.classList.remove('dialog--closed');
    document.documentElement.style.removeProperty('--gallery-media-focal-point');
  }

  closeDialog() {
    const { dialog } = this.refs;
    dialog.close();
    window.dispatchEvent(new DialogCloseEvent());
  }

  handleMediaClick() {
    if (!isMobileBreakpoint()) this.close();
  }

  /**
   * Closes the dialog when the user presses the escape key.
   *
   * @param {KeyboardEvent} event - The keyboard event.
   */
  handleKeyDown(event) {
    if (event.key !== 'Escape') return;

    event.preventDefault();
    this.close();
  }

  /**
   * Handles the click event of a thumbnail.
   * @param {number} index - The index of the thumbnail to select.
   */
  async handleThumbnailClick(index) {
    const behavior = prefersReducedMotion() ? 'instant' : 'smooth';
    this.selectThumbnail(index, { behavior });
  }

  /**
   * Handles the pointer enter event of a thumbnail.
   * @param {number} index - The index of the thumbnail to load the high-resolution image for.
   */
  async handleThumbnailPointerEnter(index) {
    const { media } = this.refs;
    if (!media[index]) return;

    this.loadHighResolutionImage(media[index]);
  }

  /**
   * Selects a thumbnail and scrolls to its matching media item by media ID.
   * @param {string} mediaId
   * @param {Object} options
   * @param {ScrollBehavior} options.behavior
   */
  async selectThumbnailByMediaId(mediaId, options = { behavior: 'smooth' }) {
    const visibleThumbs = this.#getVisibleThumbnails();
    const visibleMedia = this.#getVisibleMedia();
    const targetThumbnail = visibleThumbs.find((btn) => btn.getAttribute('data-media-id') === mediaId);
    const targetImage = visibleMedia.find((el) => el.getAttribute('data-media-id') === mediaId);
    const index = targetThumbnail ? visibleThumbs.indexOf(targetThumbnail) : visibleMedia.indexOf(targetImage);

    if (!targetThumbnail && !targetImage) return;

    visibleThumbs.forEach((button) => {
      button.setAttribute('aria-selected', `${button === targetThumbnail}`);
    });

    if (targetThumbnail && this.refs.thumbnails) {
      scrollIntoView(targetThumbnail, {
        ancestor: this.refs.thumbnails,
        behavior: options.behavior,
        block: 'center',
        inline: 'center',
      });
    }

    if (targetImage) {
      this.#scrollToMedia(targetImage, options.behavior);
      this.loadHighResolutionImage(targetImage);
    }

    this.dispatchEvent(new ZoomMediaSelectedEvent(Math.max(0, index)));
  }

  /**
   * Handles the selection of a thumbnail.
   * @param {number} index - The index of the thumbnail to select.
   * @param {Object} options - The options for the selection.
   * @param {ScrollBehavior} options.behavior - The behavior of the scroll.
   */
  async selectThumbnail(index, options = { behavior: 'smooth' }) {
    const visibleThumbs = this.#getVisibleThumbnails();
    const visibleMedia = this.#getVisibleMedia();
    if (!visibleThumbs.length) return;

    // Guard if invalid
    if (isNaN(index) || index < 0 || index >= visibleThumbs.length) return;

    const targetThumbnail = visibleThumbs[index];
    if (!targetThumbnail) return;

    const mediaId = targetThumbnail.getAttribute('data-media-id');
    if (mediaId) {
      return this.selectThumbnailByMediaId(mediaId, options);
    }

    visibleThumbs.forEach((button, i) => {
      button.setAttribute('aria-selected', `${i === index}`);
    });

    scrollIntoView(targetThumbnail, {
      ancestor: this.refs.thumbnails,
      behavior: options.behavior,
      block: 'center',
      inline: 'center',
    });

    const targetImage = visibleMedia[index];

    if (targetImage) {
      this.#scrollToMedia(targetImage, options.behavior);

      this.loadHighResolutionImage(targetImage);
    }
    this.dispatchEvent(new ZoomMediaSelectedEvent(index));
  }
}

if (!customElements.get('zoom-dialog')) {
  customElements.define('zoom-dialog', ZoomDialog);
}

/**
 * Get the most visible element from a list of elements.
 * @param {HTMLElement[]} elements - The elements to get the most visible element from.
 * @returns {Promise<HTMLElement>} A promise that resolves to the most visible element.
 */
function getMostVisibleElement(elements) {
  return new Promise((resolve) => {
    const observer = new IntersectionObserver(
      (entries) => {
        const mostVisible = entries.reduce((prev, current) =>
          current.intersectionRatio > prev.intersectionRatio ? current : prev
        );
        observer.disconnect();
        resolve(/** @type {HTMLElement} */ (mostVisible.target));
      },
      {
        threshold: Array.from({ length: 100 }, (_, i) => i / 100),
      }
    );

    for (const element of elements) {
      observer.observe(element);
    }
  });
}
