const campaignStorefront = document.querySelector("[data-storefront]");
const primaryStoreLink = document.querySelector(".intro .store-badge");
const campaignQuery = new URLSearchParams(location.search);
const campaignSource = campaignQuery.get("source");
const localizedStoreLink = document.querySelector("[data-localized-store]");
const directoryCodes = new Map([["get-indie-apps", "getindieapps"], ["plinth", "plinth"]]);
const regionalStorefronts = new Map([
  ["gb", { country: "gb", language: "en-GB" }],
  ["ca", { country: "ca", language: "en-CA" }],
  ["ca-fr", { country: "ca", language: "fr-CA" }],
]);
const directoryCode = /(?:^|\/)my-2026-story(?:\/|$)/.test(location.pathname)
  ? directoryCodes.get(campaignSource) : undefined;
let getShareSection = () => null;

if (directoryCode || campaignSource === "share") {
  for (const link of document.querySelectorAll("main nav a[lang], main section[lang][id] > h2 > a")) {
    const url = new URL(link.href);
    url.searchParams.set("source", campaignSource);
    link.href = url.href;
  }

  if (localizedStoreLink) {
    const url = new URL(localizedStoreLink.href);
    const campaign = url.searchParams.get("ct");
    if (directoryCode) {
      url.searchParams.set("ct", `et_2026_${directoryCode}_${url.pathname.split("/")[1]}`);
    } else if (campaign?.includes("_locale_")) {
      url.searchParams.set("ct", campaign.replace("_locale_", "_localshare_"));
    }
    localizedStoreLink.href = url.href;
  }
}

if (campaignStorefront && primaryStoreLink) {
  const marketNames = {
    us: "United States",
    gb: "United Kingdom",
    ca: "Canada (English)",
    "ca-fr": "Canada (français)",
    tw: "Taiwan",
    sg: "Singapore",
    jp: "Japan",
    kr: "South Korea",
    vn: "Vietnam",
    fr: "France",
    de: "Germany",
    es: "Spain",
    it: "Italy",
    br: "Brazil",
  };
  const marketLinks = new Map();
  const marketSections = new Map([["us", primaryStoreLink.closest(".intro")]]);
  const browserLocale = new Intl.Locale(navigator.language || "en");
  const defaultCanadianMarket = browserLocale.language === "fr" ? "ca-fr" : "ca";

  for (const link of document.querySelectorAll('main a[href^="https://apps.apple.com/"]')) {
    const url = new URL(link.href);
    if (url.searchParams.has("action")) continue;
    const market = url.pathname.split("/")[1];
    if (!Object.hasOwn(marketNames, market)) continue;
    const section = link.closest("section[lang][id]");
    if (section) marketSections.set(market, section);
    if (directoryCode) {
      url.searchParams.set("ct", `et_2026_${directoryCode}_${market}`);
    } else if (campaignSource === "share") {
      const campaign = url.searchParams.get("ct");
      if (campaign?.includes("_web_")) {
        url.searchParams.set("ct", campaign.replace("_web_", "_share_"));
      }
    }
    if (url.href !== link.href) link.href = url.href;
    marketLinks.set(market, url.href);
  }

  // These storefronts share the English landing page and its campaign attribution.
  for (const [market, { country, language }] of regionalStorefronts) {
    const url = new URL(marketLinks.get("us"));
    url.pathname = url.pathname.replace(/^\/us\//, `/${country}/`);
    url.searchParams.set("l", language);
    const campaign = url.searchParams.get("ct");
    if (campaign) url.searchParams.set("ct", campaign.replace(/_us$/, `_${country}`));
    marketLinks.set(market, url.href);
  }

  for (const [market, name] of Object.entries(marketNames)) {
    if (marketLinks.has(market)) campaignStorefront.add(new Option(name, market));
  }

  // A localized campaign link takes precedence over the browser's default region.
  const setDestination = () => {
    primaryStoreLink.href = marketLinks.get(campaignStorefront.value);
  };
  const getSharedMarket = () => {
    if (campaignSource !== "share") return;
    const market = campaignQuery.get("market");
    if (market === "gb") return market;
    if (market === "ca") {
      const language = campaignQuery.get("lang");
      if (language === "fr-CA") return "ca-fr";
      if (language === "en-CA") return "ca";
      return defaultCanadianMarket;
    }
  };
  const syncLanguageMarket = () => {
    const linkedMarket = [...marketSections].find(([, section]) => "#" + section.id === location.hash)?.[0];
    const browserMarket = browserLocale.region?.toLowerCase();
    const defaultMarket = browserMarket === "ca" ? defaultCanadianMarket : browserMarket;
    campaignStorefront.value = linkedMarket ?? getSharedMarket() ?? (marketLinks.has(defaultMarket) ? defaultMarket : "us");
    setDestination();
  };
  syncLanguageMarket();
  campaignStorefront.addEventListener("change", setDestination);
  window.addEventListener("hashchange", syncLanguageMarket);
  campaignStorefront.closest("[data-storefront-control]").hidden = false;

  getShareSection = () => marketSections.get(campaignStorefront.value);
}

const sharePanel = document.querySelector("[data-share-panel]");
if (sharePanel) {
  const shareButton = sharePanel.querySelector("button");
  const shareStatus = sharePanel.querySelector("[role=status]");
  const manualLink = sharePanel.querySelector("input");
  const nativeShare = typeof navigator.share === "function";
  if (!nativeShare) {
    shareButton.textContent = sharePanel.dataset.copyLabel ?? "Copy page link";
  }
  sharePanel.hidden = false;

  shareButton.addEventListener("click", async () => {
    const canonical = document.querySelector('link[rel="canonical"]');
    const shareURL = new URL(canonical.href);
    const section = getShareSection();
    if (section) shareURL.hash = section.id;
    shareURL.searchParams.set("source", "share");
    const region = regionalStorefronts.get(campaignStorefront?.value);
    if (region) {
      shareURL.searchParams.set("market", region.country);
      if (region.country === "ca") shareURL.searchParams.set("lang", region.language);
    }
    const title = section?.querySelector("h2")?.textContent ?? document.querySelector("h1").textContent;
    manualLink.hidden = true;
    shareStatus.textContent = "";

    try {
      if (nativeShare) {
        await navigator.share({ title, url: shareURL.href });
      } else {
        await navigator.clipboard.writeText(shareURL.href);
        shareStatus.textContent = sharePanel.dataset.copied ?? "Link copied.";
      }
    } catch (error) {
      if (error.name === "AbortError") return;
      manualLink.value = shareURL.href;
      manualLink.hidden = false;
      manualLink.select();
      shareStatus.textContent = sharePanel.dataset.manual ?? "Copy the selected link to share it.";
    }
  });
}
