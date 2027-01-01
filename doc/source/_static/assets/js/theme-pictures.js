/*
 * Follow Furo's explicit theme setting for <picture> elements from the README.
 *
 * GitHub handles prefers-color-scheme natively. In the Sphinx documentation,
 * Furo can override the system colour scheme with body[data-theme], so sync
 * the image source whenever the theme changes.
 */
(function () {
  "use strict";

  function prefersDark() {
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  }

  function isDarkTheme() {
    var theme = document.body && document.body.dataset.theme;
    if (theme === "dark") {
      return true;
    }
    if (theme === "light") {
      return false;
    }
    return prefersDark();
  }

  function syncPictures() {
    var dark = isDarkTheme();
    document.querySelectorAll("picture").forEach(function (picture) {
      var image = picture.querySelector("img");
      if (!image) {
        return;
      }

      var darkSrc = image.dataset.darkSrc;
      var lightSrc = image.dataset.lightSrc;
      if (!darkSrc || !lightSrc) {
        var sources = Array.from(picture.querySelectorAll("source"));
        var darkSource = sources.find(function (source) {
          return (source.getAttribute("media") || "").includes("dark");
        });
        var lightSource = sources.find(function (source) {
          return (source.getAttribute("media") || "").includes("light");
        });
        if (!darkSource) {
          return;
        }
        darkSrc = darkSource.getAttribute("srcset");
        lightSrc = lightSource
          ? lightSource.getAttribute("srcset")
          : image.getAttribute("src");
        if (!darkSrc || !lightSrc) {
          return;
        }
        image.dataset.darkSrc = darkSrc;
        image.dataset.lightSrc = lightSrc;
        // Disable media sources so assigning the image source takes effect.
        sources.forEach(function (source) {
          source.setAttribute("media", "not all");
        });
      }

      var src = dark ? darkSrc : lightSrc;
      if (image.getAttribute("src") !== src) {
        image.setAttribute("src", src);
      }
    });
  }

  function setup() {
    syncPictures();
    if (document.body) {
      new MutationObserver(syncPictures).observe(document.body, {
        attributes: true,
        attributeFilter: ["data-theme"],
      });
    }
    var query = window.matchMedia("(prefers-color-scheme: dark)");
    if (query.addEventListener) {
      query.addEventListener("change", syncPictures);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
