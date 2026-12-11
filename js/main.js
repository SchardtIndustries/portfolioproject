// Progressive enhancement: content and navigation remain usable without JavaScript.
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-year]').forEach(node => { node.textContent = new Date().getFullYear(); });
  const toggle = document.querySelector('.nav-toggle');
  const links = document.querySelector('.nav-links');
  const closeMenu = () => { links?.classList.remove('is-open'); toggle?.setAttribute('aria-expanded', 'false'); };
  if (toggle && links) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(open));
      links.classList.toggle('is-open', open);
    });
    links.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
    document.addEventListener('keydown', event => { if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { closeMenu(); toggle.focus(); } });
    document.addEventListener('click', event => { if (!event.target.closest('.site-nav')) closeMenu(); });
    window.matchMedia('(min-width: 761px)').addEventListener('change', closeMenu);
  }
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  if ('IntersectionObserver' in window && !reducedMotion.matches) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) { entry.target.classList.remove('reveal-pending'); observer.unobserve(entry.target); }
      });
    }, { threshold: 0.08 });
    document.querySelectorAll('.section-heading, .work-card, .expertise-grid article, .process-list article, .cta-section').forEach(node => {
      node.classList.add('reveal', 'reveal-pending'); observer.observe(node);
    });
    reducedMotion.addEventListener('change', () => {
      if (reducedMotion.matches) { document.querySelectorAll('.reveal-pending').forEach(node => node.classList.remove('reveal-pending')); observer.disconnect(); }
    });
  }
  const closeBanner = document.getElementById('ios-banner-close');
  closeBanner?.addEventListener('click', () => document.getElementById('ios-banner')?.classList.add('ios-banner--hidden'));
});
