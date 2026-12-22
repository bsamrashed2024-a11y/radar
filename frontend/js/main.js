import { initRouter } from './router.js';

document.addEventListener('DOMContentLoaded', () => {
  initRouter();
});

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('../service-worker.js').catch(() => {
      /* التسجيل قد يفشل عند فتح الملف مباشرة — مقبول */
    });
  });
}
