// Background service worker
// Keeps extension alive and handles navigation events

chrome.webNavigation.onCompleted.addListener((details) => {
  if (details.frameId !== 0) return;
  console.log('Page loaded, content script active for:', details.url);
});