const galleryLinks = document.querySelector('.gallery-links');
const gallery = document.querySelector('.stage');

galleryLinks.addEventListener('click', (event) => {
  const link = event.target.closest('a');
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

  const screenshot = document.getElementById(link.hash.slice(1));
  if (!gallery.contains(screenshot)) return;

  event.preventDefault();
  const gutter = parseFloat(getComputedStyle(gallery).scrollPaddingLeft);
  gallery.scrollTo({
    left: gallery.scrollLeft + screenshot.getBoundingClientRect().left
      - gallery.getBoundingClientRect().left - gutter,
    behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
  });
});
