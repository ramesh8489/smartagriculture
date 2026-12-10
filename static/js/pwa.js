// PWA Registration & Install Prompt Handler
document.addEventListener('DOMContentLoaded', () => {
  // 1. Register Service Worker
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker
        .register('/sw.js', { scope: '/' })
        .then((registration) => {
          console.log('FarmMgmt PWA ServiceWorker active. Scope:', registration.scope);
        })
        .catch((error) => {
          console.warn('FarmMgmt PWA ServiceWorker registration failed:', error);
        });
    });
  }

  // 2. Install Prompt Banner
  let deferredPrompt = null;
  const installBtn = document.getElementById('pwaInstallBtn');

  window.addEventListener('beforeinstallprompt', (e) => {
    // Prevent default mini-infobar on mobile Chrome
    e.preventDefault();
    deferredPrompt = e;
    if (installBtn) {
      installBtn.classList.remove('d-none');
    }
  });

  if (installBtn) {
    installBtn.addEventListener('click', async () => {
      if (!deferredPrompt) return;
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      console.log('PWA User install choice:', outcome);
      deferredPrompt = null;
      installBtn.classList.add('d-none');
    });
  }

  window.addEventListener('appinstalled', () => {
    console.log('FarmMgmt PWA installed successfully.');
    if (installBtn) {
      installBtn.classList.add('d-none');
    }
  });

  // 3. Online / Offline status notification
  window.addEventListener('offline', () => {
    showPwaToast('You are currently working offline.', 'warning');
  });

  window.addEventListener('online', () => {
    showPwaToast('Internet connection restored.', 'success');
  });

  function showPwaToast(msg, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed bottom-0 end-0 m-3 shadow-lg z-3`;
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
      <i class="bi bi-info-circle me-1"></i> ${msg}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alertDiv);
    setTimeout(() => alertDiv.remove(), 4000);
  }
});
