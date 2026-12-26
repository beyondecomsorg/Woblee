import { CartAddEvent, CartErrorEvent, CartUpdateEvent, ThemeEvents } from '@theme/events';

class ProductStudio extends HTMLElement {
  #abort;
  #busy = false;

  connectedCallback() {
    this.#abort = new AbortController();
    const { signal } = this.#abort;

    this.variants = JSON.parse(this.querySelector('[data-pds-variants]').textContent);
    this.form = this.querySelector('form.pds__form');
    this.cartTotal = Number(this.dataset.cartTotal) || 0;

    this.addEventListener('click', this.#onClick, { signal });
    this.addEventListener('change', this.#onChange, { signal });
    this.form?.addEventListener('submit', this.#onSubmit, { signal });

    document.addEventListener(
      ThemeEvents.cartUpdate,
      (event) => {
        const total = event.detail?.resource?.total_price;
        if (typeof total !== 'number') return;
        this.cartTotal = total;
        this.#updateOffer();
      },
      { signal }
    );

    this.#initGallery(signal);
    this.#initTabs(signal);
    this.#initSticky(signal);
    this.#initBar(signal);
    this.#loadBundle(signal);
    this.#updateVariant({ initial: true });
  }

  disconnectedCallback() {
    this.#abort?.abort();
  }

  /* Variants */

  get optionSets() {
    return [...this.querySelectorAll('[data-pds-option]')];
  }

  get selected() {
    return this.optionSets.map((set) => set.querySelector('input:checked')?.value ?? null);
  }

  /** The fully chosen variant, or null while an option is missing or the combination does not exist. */
  get variant() {
    const selected = this.selected;
    if (!selected.length) return this.variants[0] ?? null;
    return this.variants.find((variant) => variant.options.every((value, i) => value === selected[i])) ?? null;
  }

  #updateVariant({ initial = false } = {}) {
    if (!this.form) return;
    const selected = this.selected;
    const complete = selected.every(Boolean);
    const variant = this.variant;
    const matches = this.variants.filter((v) => v.options.every((value, i) => !selected[i] || value === selected[i]));
    const shown = variant ?? matches.find((v) => v.available) ?? matches[0];

    this.optionSets.forEach((set, index) => {
      const label = set.querySelector('[data-pds-option-value]');
      if (label) label.textContent = selected[index] ?? '';
      for (const input of set.querySelectorAll('input')) {
        const available = this.variants.some(
          (v) =>
            v.available &&
            v.options[index] === input.value &&
            v.options.every((value, i) => i === index || !selected[i] || value === selected[i])
        );
        input.closest('.pds__pill').classList.toggle('is-sold-out', !available);
      }
    });

    if (shown) {
      this.querySelector('[data-pds-price]').textContent = shown.priceText;
      const compare = this.querySelector('[data-pds-compare]');
      compare.textContent = shown.compareText ?? '';
      compare.hidden = !shown.compareText;
      this.querySelector('[data-pds-bar-option]').textContent = selected.every(Boolean)
        ? selected.join(' / ')
        : `Select ${this.optionSets[selected.indexOf(null)]?.dataset.name.toLowerCase() ?? ''}`;
      const discount = this.querySelector('[data-pds-discount]');
      discount.hidden = !shown.compareText;
      discount.textContent = shown.compareText
        ? `${Math.floor(((shown.compare - shown.price) * 100) / shown.compare)}% off`
        : '';
    }

    const purchasable = complete ? Boolean(variant?.available) : matches.some((v) => v.available);
    const buyNow = this.querySelector('[data-pds-buy-now]');
    if (buyNow) {
      buyNow.hidden = !purchasable;
      // Razorpay handles clicks before the page can cancel them, so its button stays
      // covered and inert until every option is chosen.
      buyNow.querySelector('[data-pds-buy-guard]').hidden = complete;
      buyNow.querySelector('[data-pds-buy-now-content]').inert = !complete;
    }

    if (variant && !initial) {
      const input = this.form.elements.namedItem('id');
      input.value = String(variant.id);
      input.dispatchEvent(new Event('change', { bubbles: true }));

      const url = new URL(window.location.href);
      url.searchParams.set('variant', String(variant.id));
      history.replaceState(history.state, '', url);
    }

    if (shown && !initial) this.#showMedia(shown.mediaId);
    this.querySelector('.pds__actions').classList.toggle('is-sold-out', !purchasable);
    this.shown = shown;
    this.purchasable = purchasable;
    this.exists = complete ? Boolean(variant) : matches.length > 0;
    this.#updateButton();
    this.#updateOffer();
  }

  #validateOptions() {
    const missing = this.optionSets.filter((set) => !set.querySelector('input:checked'));
    this.optionSets.forEach((set) => set.classList.toggle('has-error', missing.includes(set)));
    if (!missing.length) {
      this.#showError('');
      return true;
    }
    this.#showError(`Please choose a ${missing[0].dataset.name.toLowerCase()}.`);
    missing[0].querySelector('input')?.focus({ preventScroll: true });
    const top = missing[0].getBoundingClientRect().top;
    if (top < 120 || top > window.innerHeight - 160) missing[0].scrollIntoView({ block: 'center', behavior: 'smooth' });
    return false;
  }

  /* Cart */

  get quantity() {
    return Math.max(1, parseInt(this.form?.elements.namedItem('quantity')?.value, 10) || 1);
  }

  get bundleRows() {
    return [...this.querySelectorAll('[data-pds-bundle-row]')].filter((row) => row.querySelector('.pds__bundle-check').checked);
  }

  #bundleItem(row) {
    const select = row.querySelector('select');
    const check = row.querySelector('.pds__bundle-check');
    const option = select?.selectedOptions[0];
    return {
      id: Number(select ? select.value : check.dataset.variantId),
      price: Number((select ? option?.dataset.price : check.dataset.price) ?? 0),
    };
  }

  #updateButton() {
    const button = this.querySelector('[data-pds-add]');
    if (!button) return;
    const { textAdd, textSoldOut, textUnavailable } = this.dataset;
    const extra = this.bundleRows.length;
    let text = extra ? `${textAdd} (${extra + 1})` : textAdd;
    if (!this.exists) text = textUnavailable;
    else if (!this.purchasable) text = textSoldOut;

    const disabled = !this.purchasable || this.#busy;
    for (const element of [button, this.querySelector('[data-pds-bar-add]')]) {
      if (!element) continue;
      element.textContent = text;
      element.disabled = disabled;
    }
    this.#updateBundleTotal(extra, disabled);
  }

  #updateBundleTotal(extra, disabled) {
    const box = this.querySelector('[data-pds-bundle-total]');
    const barPrice = this.querySelector('[data-pds-bar-price]');
    if (!this.shown) return;
    barPrice.textContent = this.shown.priceText;
    if (!box) return;
    box.hidden = !extra;
    if (!extra) return;
    const total = this.bundleRows.reduce(
      (sum, row) => sum + this.#bundleItem(row).price,
      this.shown.price * this.quantity
    );
    box.querySelector('[data-pds-bundle-count]').textContent = `Total for ${extra + 1} products`;
    box.querySelector('[data-pds-bundle-price]').textContent = this.#money(total);
    barPrice.textContent = this.#money(total);
    box.querySelector('[data-pds-bundle-add]').disabled = disabled;
  }

  #onSubmit = async (event) => {
    event.preventDefault();
    if (this.#busy || !this.#validateOptions()) return;

    const variant = this.variant;
    if (!variant?.available) return;

    const rows = this.bundleRows;
    const incomplete = rows.find((row) => !this.#bundleItem(row).id);
    rows.forEach((row) => row.classList.toggle('has-error', row === incomplete));
    if (incomplete) {
      this.#showError('Choose an option for each extra product you ticked.');
      incomplete.querySelector('select')?.focus();
      return;
    }

    const items = [
      { id: variant.id, quantity: this.quantity },
      ...rows.map((row) => ({ id: this.#bundleItem(row).id, quantity: 1 })),
    ];
    const sections = [...document.querySelectorAll('cart-items-component')]
      .map((element) => element.dataset.sectionId)
      .filter(Boolean);

    this.#busy = true;
    this.#updateButton();

    try {
      const response = await fetch(Theme.routes.cart_add_url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ items, sections: [...new Set(sections)].join(',') }),
      });
      const data = await response.json();

      if (!response.ok || data.status) {
        const message = data.description || data.message || 'Could not add this to your cart.';
        this.#showError(message);
        this.dispatchEvent(new CartErrorEvent(this.form.id, message, data.description, data.errors));
        return;
      }

      const detail = {
        productId: this.dataset.productId,
        sections: data.sections,
      };
      this.dispatchEvent(
        new CartAddEvent(undefined, String(variant.id), {
          ...detail,
          source: 'product-form-component',
          itemCount: items.reduce((total, item) => total + item.quantity, 0),
        })
      );
      this.querySelector('[data-pds-status]').textContent = 'Added to cart';
      rows.forEach((row) => (row.querySelector('.pds__bundle-check').checked = false));

      const cart = await fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json());
      this.dispatchEvent(
        new CartUpdateEvent(cart, String(variant.id), {
          ...detail,
          source: 'product-form-cart-sync',
          itemCount: cart.item_count,
        })
      );
    } catch (error) {
      console.error(error);
      this.#showError('Something went wrong. Please check your cart and try again.');
    } finally {
      this.#busy = false;
      this.#updateButton();
      this.#updateOffer();
    }
  };

  #showError(message) {
    const element = this.querySelector('[data-pds-error]');
    if (!element) return;
    element.textContent = message;
    element.hidden = !message;
  }

  #updateOffer() {
    const offer = this.querySelector('[data-pds-offer]');
    if (!offer) return;
    const goal = Number(offer.dataset.pdsOffer);
    const left = Math.max(0, goal - this.cartTotal);
    offer.querySelector('[data-pds-offer-text]').textContent = left
      ? `Add ${this.#money(left)} more to your cart to get ${offer.dataset.reward}`
      : `Your cart qualifies for ${offer.dataset.reward}`;
    offer.querySelector('[data-pds-offer-fill]').style.width = `${Math.min(100, (this.cartTotal / goal) * 100)}%`;
  }

  #money(cents) {
    const amount = new Intl.NumberFormat('en-IN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(cents / 100);
    return this.dataset.moneyFormat.replace(/\{\{\s*\w+\s*\}\}/, () => amount);
  }

  /* Events */

  #onClick = (event) => {
    // A click on the dialog element itself is a click on its backdrop.
    if (event.target.matches('.pds__drawer')) {
      event.target.close();
      return;
    }
    const target = event.target.closest('button');
    if (!target) return;

    if (target.dataset.pdsStep) {
      const input = this.form.elements.namedItem('quantity');
      if (Number(target.dataset.pdsStep) > 0) input.stepUp();
      else input.stepDown();
      input.dispatchEvent(new Event('change', { bubbles: true }));
    } else if (target.dataset.pdsZoom) {
      const dialog = this.querySelector('[data-pds-zoom-dialog]');
      const image = dialog.querySelector('img');
      image.src = target.dataset.pdsZoom;
      image.alt = target.querySelector('img')?.alt ?? '';
      dialog.showModal();
    } else if ('pdsZoomClose' in target.dataset) {
      target.closest('dialog').close();
    } else if (target.dataset.pdsOpen) {
      const dialog = document.getElementById(target.dataset.pdsOpen);
      dialog.showModal();
      dialog.scrollTop = 0;
    } else if ('pdsClose' in target.dataset) {
      target.closest('dialog').close();
    } else if ('pdsBuyGuard' in target.dataset) {
      this.#validateOptions();
    } else if ('pdsShare' in target.dataset) {
      this.#share(target);
    }
  };

  #onChange = (event) => {
    const { target } = event;
    if (target.closest('[data-pds-option]')) {
      target.closest('[data-pds-option]').classList.remove('has-error');
      this.#showError('');
      this.#updateVariant();
    } else if (target.name === 'quantity') {
      const min = Number(target.min) || 1;
      if (!(Number(target.value) >= min)) target.value = String(min);
      if (target.max && Number(target.value) > Number(target.max)) target.value = target.max;
      this.#updateButton();
    } else {
      const row = target.closest('[data-pds-bundle-row]');
      if (!row) return;
      if (target.matches('select')) row.querySelector('.pds__bundle-check').checked = Boolean(target.value);
      row.classList.remove('has-error');
      this.#showError('');
      this.#updateButton();
    }
  };

  async #share(button) {
    const { url, title } = button.dataset;
    const status = this.querySelector('[data-pds-status]');
    try {
      if (navigator.share) {
        await navigator.share({ title, url });
      } else {
        await navigator.clipboard.writeText(url);
        if (status) status.textContent = 'Link copied';
        button.title = 'Link copied';
      }
    } catch (error) {
      if (error.name !== 'AbortError') console.error(error);
    }
  }

  /* Gallery */

  #initGallery(signal) {
    this.gallery = this.querySelector('[data-pds-gallery]');
    const count = this.querySelector('[data-pds-slide]');
    if (!this.gallery || !count) return;
    const bar = this.querySelector('[data-pds-progress]');
    const total = this.gallery.children.length;
    const update = () => {
      const index = Math.min(total - 1, Math.round(this.gallery.scrollLeft / (this.gallery.clientWidth || 1)));
      count.textContent = String(index + 1);
      bar.style.width = `${((index + 1) / total) * 100}%`;
    };
    this.gallery.addEventListener('scroll', update, { passive: true, signal });
    update();
  }

  #showMedia(mediaId) {
    const item = mediaId && this.gallery?.querySelector(`[data-media-id="${mediaId}"]`);
    if (!item || item === this.gallery.firstElementChild) return;
    this.gallery.prepend(item);
    this.gallery.scrollTo({ left: 0 });
  }

  /* Tabs */

  #initTabs(signal) {
    const tabs = [...this.querySelectorAll('[role="tab"]')];
    const activate = (tab) => {
      for (const other of tabs) {
        const active = other === tab;
        other.setAttribute('aria-selected', String(active));
        other.tabIndex = active ? 0 : -1;
        this.querySelector(`#${CSS.escape(other.getAttribute('aria-controls'))}`).hidden = !active;
      }
    };
    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => activate(tab), { signal });
      tab.addEventListener(
        'keydown',
        (event) => {
          const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
          if (!step) return;
          event.preventDefault();
          const next = tabs[(index + step + tabs.length) % tabs.length];
          activate(next);
          next.focus();
        },
        { signal }
      );
    });
  }

  /* Sidebar: when taller than the screen, stick by its bottom edge so nothing is unreachable. */

  #initSticky(signal) {
    const sidebar = this.querySelector('.pds__sidebar');
    const update = () => {
      this.style.setProperty('--pds-sticky-room', `${window.innerHeight - sidebar.offsetHeight - 16}px`);
    };
    const observer = new ResizeObserver(update);
    observer.observe(sidebar);
    signal.addEventListener('abort', () => observer.disconnect());
    window.addEventListener('resize', update, { signal });
  }

  /* Sticky bar: shown once the main button has scrolled away, hidden again at the footer. */

  #initBar(signal) {
    const bar = this.querySelector('[data-pds-bar]');
    const button = this.querySelector('[data-pds-add]');
    if (!bar || !button) return;
    let passed = false;
    let atFooter = false;
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.target === button) passed = !entry.isIntersecting && entry.boundingClientRect.top < 100;
        else atFooter = entry.isIntersecting;
      }
      const visible = passed && !atFooter;
      bar.classList.toggle('is-visible', visible);
      bar.inert = !visible;
    }, { rootMargin: '-70px 0px 0px' });
    observer.observe(button);
    const footer = document.querySelector('footer');
    if (footer) observer.observe(footer);
    signal.addEventListener('abort', () => observer.disconnect());
  }

  /* Bought together */

  async #loadBundle(signal) {
    const box = this.querySelector('[data-pds-bundle]');
    if (!box?.dataset.url) return;
    try {
      const response = await fetch(box.dataset.url, { signal });
      if (!response.ok) return;
      const html = new DOMParser().parseFromString(await response.text(), 'text/html');
      const rows = html.querySelectorAll('[data-pds-bundle-row]');
      if (!rows.length) return;
      box.querySelector('[data-pds-bundle-rows]').replaceChildren(...rows);
      box.hidden = false;
    } catch (error) {
      if (error.name !== 'AbortError') console.error(error);
    }
  }
}

if (!customElements.get('product-studio')) customElements.define('product-studio', ProductStudio);
