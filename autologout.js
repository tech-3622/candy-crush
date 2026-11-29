// Safe auto-logout: Never logs out during internal page navigation or file selection
let isInternalAction = false;

document.addEventListener('click', (e) => {
  const link = e.target.closest('a');
  if (link && link.href && link.href.startsWith(window.location.origin)) {
    isInternalAction = true;
  }
  if (e.target.type === 'file' || e.target.type === 'submit') {
    isInternalAction = true;
  }
});

window.addEventListener('beforeunload', () => {
  // Only send logout if user is actually leaving the site, not clicking internal links
  if (!isInternalAction) {
    navigator.sendBeacon('/logout');
  }
});
