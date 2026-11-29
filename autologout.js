// Auto-logout beacon when user leaves the page or switches apps
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') {
    navigator.sendBeacon('/logout');
  }
});

window.addEventListener('pagehide', () => {
  navigator.sendBeacon('/logout');
});
