// Philémon Bordereau — personal website

// Height of a banner: the full window width, and the picture's own ratio. Set
// explicitly rather than with aspect-ratio alone, which some engines combine badly
// with a stretched flex item and end up narrower than the window.
function fitHero(hero, image, maxScreen) {
  const ratio = image.naturalHeight / image.naturalWidth;
  const apply = function () {
    let height = Math.round(hero.clientWidth * ratio);
    if (maxScreen) height = Math.min(height, Math.round(window.innerHeight * maxScreen));
    hero.style.height = height + "px";
  };
  apply();
  window.addEventListener("resize", apply);
}

// Home banner: one of images/panorama1.jpg … panorama19.jpg, chosen at random.
// The banner takes the ratio of the image it picks, so the panorama is never cropped.
// It starts at a random number and walks forward until a file exists, so a missing
// picture never leaves the banner empty.
(function () {
  const hero = document.getElementById("hero");
  if (!hero || hero.dataset.hero !== "panorama") return;

  const count = 19;
  const start = Math.floor(Math.random() * count);

  function fit(image) {
    hero.style.backgroundImage = 'url("' + image.src + '")';
    fitHero(hero, image);
  }

  let tries = 0;
  function attempt() {
    if (tries >= count) return;                     // nothing found: CSS fallback stays
    const number = ((start + tries++) % count) + 1;
    const base = "images/panorama" + number;

    const jpg = new Image();
    jpg.onload = function () { fit(jpg); };
    jpg.onerror = function () {
      const jpeg = new Image();
      jpeg.onload = function () { fit(jpeg); };
      jpeg.onerror = attempt;
      jpeg.src = base + ".jpeg";
    };
    jpg.src = base + ".jpg";
  }

  attempt();
})();

// The research banner shows profile2 whole, so its height follows the picture.
(function () {
  const hero = document.querySelector('[data-hero="research"]');
  if (!hero) return;

  function load(url, fallback) {
    const probe = new Image();
    probe.onload = function () { fitHero(hero, probe); };
    probe.onerror = fallback || null;
    probe.src = url;
  }

  load("images/profile2.jpg", function () { load("images/profile2.jpeg"); });
})();

// Other banner: one of images/other1.jpeg … other5.jpeg, chosen at random, like the
// panoramas on the home page. Its height follows the picture, capped so that the
// banner still fits on the screen. profile3.jpg, set in the stylesheet, stays only
// if none of the five is there.
(function () {
  const hero = document.querySelector('[data-hero="other"]');
  if (!hero) return;

  const count = 5;
  const start = Math.floor(Math.random() * count);

  function show(url, onerror) {
    const probe = new Image();
    probe.onload = function () {
      hero.style.backgroundImage = 'url("' + probe.src + '")';
      hero.style.backgroundPosition = "center";
      fitHero(hero, probe, 0.88);
    };
    probe.onerror = onerror || null;
    probe.src = url;
  }

  let tries = 0;
  function attempt() {
    if (tries >= count) return;                     // nothing found: CSS fallback stays
    const number = ((start + tries++) % count) + 1;
    const base = "images/other" + number;
    show(base + ".jpeg", function () { show(base + ".jpg", attempt); });
  }

  attempt();
})();

// Mobile menu
(function () {
  const burger = document.getElementById("burger");
  const links = document.getElementById("nav-links");
  if (!burger || !links) return;

  const setOpen = (open) => {
    links.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open ? "true" : "false");
  };

  burger.addEventListener("click", () => {
    setOpen(burger.getAttribute("aria-expanded") !== "true");
  });

  links.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setOpen(false);
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 760) setOpen(false);
  });
})();
