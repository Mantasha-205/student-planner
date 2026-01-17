const CACHE_NAME = "student-planner-v1";

const URLS_TO_CACHE = [
  "/tasks/",
  "/tasks/add/",
  "/static/tasks/manifest.json",
];

// INSTALL → cache important pages
self.addEventListener("install", (event) => {
  console.log("Service Worker Installed");
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      console.log("Caching app shell");
      return cache.addAll(URLS_TO_CACHE);
    })
  );
});

// ACTIVATE → clean old caches
self.addEventListener("activate", (event) => {
  console.log("Service Worker Activated");
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cache) => {
          if (cache !== CACHE_NAME) {
            return caches.delete(cache);
          }
        })
      );
    })
  );
});

// FETCH → cache-first strategy (offline support)
self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((response) => {
      return response || fetch(event.request);
    })
  );
});

self.addEventListener("push", function (event) {
  const data = event.data ? event.data.json() : {};

  self.registration.showNotification(
    data.title || "Student Planner",
    {
      body: data.body || "You have a task reminder",
      icon: "/static/tasks/icon-192.png",
      badge: "/static/tasks/icon-192.png",
    }
  );
});
self.addEventListener("notificationclick", event => {
  event.notification.close();
  event.waitUntil(
    clients.openWindow("/tasks/")
  );
});

