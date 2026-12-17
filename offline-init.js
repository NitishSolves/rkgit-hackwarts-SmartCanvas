(() => {
  // Keep old note origins and protected preview deployments untouched.
  if (!('serviceWorker' in navigator) ||
    !['www.studycanvas.me', 'localhost', '127.0.0.1'].includes(location.hostname)) return;
  navigator.serviceWorker.register('/offline-worker.js', { updateViaCache: 'none' }).catch(() => {
    // A denied or full cache does not prevent normal online or local-storage use.
  });
})();
