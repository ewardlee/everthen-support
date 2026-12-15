const campaignStorefront = document.querySelector("[data-storefront]");
const primaryStoreLink = document.querySelector(".intro .store-badge");
const guideStoreLink = document.querySelector("[data-guide-store]");
const campaignQuery = new URLSearchParams(location.search);
const campaignSource = campaignQuery.get("source");
const facebookProfileVisit = campaignSource === "facebook-page";
const facebookProfileSeasonCodes = new Map([
  ["christmas-memories", "et_fb_profile_christmas"],
  ["my-2026-story", "et_fb_profile_2026"],
  ["new-year-new-stories", "et_fb_profile_newyear"],
]);
const facebookProfileSeasonCode = facebookProfileVisit
  ? facebookProfileSeasonCodes.get(location.pathname.split("/").find(part => facebookProfileSeasonCodes.has(part)))
  : undefined;
const annualPressVisit = campaignSource === "press" && /(?:^|\/)my-2026-story(?:\/|$)/.test(location.pathname);
const localizedStoreLink = document.querySelector("[data-localized-store]");
const previewStoreLinks = document.querySelectorAll("[data-preview-store]");
const standaloneDemoLink = document.querySelector("[data-standalone-demo]");
const demoAnnualLink = document.querySelector("[data-demo-year-story]");
const storefrontReviewLink = document.querySelector("[data-storefront-review]");
const directoryCodes = new Map([
  ["get-indie-apps", "getindieapps"],
  ["plinth", "plinth"],
  ["techtools", "techtools"],
]);
const regionalStorefronts = new Map([
  ["au", { country: "au", language: "en-AU" }],
  ["gb", { country: "gb", language: "en-GB" }],
  ["ca", { country: "ca", language: "en-CA" }],
  ["ca-fr", { country: "ca", language: "fr-CA" }],
  ["ie", { country: "ie", language: "en-IE" }],
  ["nz", { country: "nz", language: "en-NZ" }],
  ["dz", { country: "dz", language: "fr-FR" }],
  ["mx", { country: "mx", language: "es-MX" }],
]);
const localizedStoreLanguages = new Map([
  ["us", "en-US"], ["tw", "zh-TW"], ["sg", "zh-Hans"], ["jp", "ja-JP"],
  ["kr", "ko-KR"], ["vn", "vi-VN"], ["fr", "fr-FR"], ["de", "de-DE"],
  ["es", "es-ES"], ["it", "it-IT"], ["br", "pt-BR"],
]);
const marketNames = {
  us: "United States",
  gb: "United Kingdom",
  au: "Australia",
  ca: "Canada (English)",
  "ca-fr": "Canada (français)",
  ie: "Ireland",
  nz: "New Zealand",
  dz: "Algérie (français)",
  mx: "México (español)",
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
const directoryCode = /(?:^|\/)(?:my-2026-story|demo)(?:\/|$)/.test(location.pathname)
  ? directoryCodes.get(campaignSource) : undefined;

function annualPressCode(url) {
  const market = url.pathname.split("/")[1];
  if (market === "ca") {
    const language = url.searchParams.get("l") === "fr-CA" ? "fr" : "en";
    return `et_2026_press_ca_${language}`;
  }
  return `et_2026_press_${market}`;
}

const homeStoreLinks = document.querySelectorAll("[data-home-store]");
if (facebookProfileVisit && (homeStoreLinks.length || facebookProfileSeasonCode)) {
  for (const link of document.querySelectorAll("main a[href]")) {
    const url = new URL(link.href);
    if (url.origin === location.origin && url.pathname.split("/").some(part => facebookProfileSeasonCodes.has(part))) {
      url.searchParams.set("source", campaignSource);
      link.href = url.href;
    }
    if (facebookProfileSeasonCode && url.origin === "https://apps.apple.com" && url.searchParams.has("ct")) {
      url.searchParams.set("ct", facebookProfileSeasonCode);
      link.href = url.href;
    }
  }
}
if (homeStoreLinks.length) {
  const browserLocale = new Intl.Locale(navigator.language || "en");
  const requestedMarket = campaignQuery.get("market");
  const useRequestedMarket = (campaignSource === "demo-export" || facebookProfileVisit) &&
    Object.hasOwn(marketNames, requestedMarket) && requestedMarket !== "ca-fr";
  const market = useRequestedMarket ? requestedMarket : browserLocale.region?.toLowerCase();
  const canadianFrench = useRequestedMarket ? campaignQuery.get("lang") === "fr-CA" : browserLocale.language === "fr";
  const marketLocale = market === "ca" && canadianFrench
    ? "fr-CA"
    : regionalStorefronts.get(market)?.language ?? localizedStoreLanguages.get(market);

  if (marketLocale) {
    const useMarketLanguage = useRequestedMarket || browserLocale.language === new Intl.Locale(marketLocale).language;
    for (const link of document.querySelectorAll("[data-home-store], [data-home-review]")) {
      const url = new URL(link.href);
      url.pathname = `/${market}/app/id6846756552`;
      if (useMarketLanguage) url.searchParams.set("l", marketLocale);
      link.href = url.href;
    }
  }
  if (facebookProfileVisit) {
    for (const link of homeStoreLinks) {
      const url = new URL(link.href);
      url.searchParams.set("ct", "et_fb_profile_home");
      link.href = url.href;
    }
    const demoLink = document.querySelector("[data-home-demo]");
    const demoURL = new URL(demoLink.href);
    demoURL.searchParams.set("source", campaignSource);
    demoLink.href = demoURL.href;
  }
  if (campaignSource === "demo-export") {
    const priceLink = document.querySelector("[data-home-price]");
    const url = new URL(priceLink.href);
    url.searchParams.set("ct", "et_demo_export_formats");
    priceLink.href = url.href;
  }
}

// Facebook preview cards can drop the custom source but keep Facebook's click parameter.
const facebookCampaignVisit = campaignSource === "facebook" || (campaignSource === null && campaignQuery.has("fbclid"));
if (facebookCampaignVisit) {
  for (const link of document.querySelectorAll("a[data-preserve-facebook-source]")) {
    const url = new URL(link.href);
    url.searchParams.set("source", "facebook");
    link.href = url.href;
  }
}
const referralCampaignAttribute = facebookCampaignVisit ? "data-facebook-campaign"
  : campaignSource === document.querySelector("main[data-reddit-source]")?.dataset.redditSource
    ? "data-reddit-campaign" : null;
if (referralCampaignAttribute) {
  for (const link of document.querySelectorAll(`a[${referralCampaignAttribute}]`)) {
    const url = new URL(link.href);
    url.searchParams.set("ct", link.getAttribute(referralCampaignAttribute));
    link.href = url.href;
  }
}

const demoStore = document.querySelector("[data-demo-store]");
const pressDemoStore = document.querySelector("[data-press-demo-store]");
const demoDestination = demoStore ?? pressDemoStore;
if (demoDestination) {
  const exportsLink = document.querySelector("[data-demo-exports]");
  const fromHome = campaignSource === "home" || facebookProfileVisit;
  const fromDemoShare = campaignSource === "demo-share";
  const fromPress = Boolean(pressDemoStore) || campaignSource === "press";
  let market = campaignQuery.get("market");
  let language = campaignQuery.get("lang");
  if (fromHome || fromDemoShare || fromPress || !campaignSource) {
    const browserLocale = new Intl.Locale(navigator.language || "en");
    const browserMarket = browserLocale.region?.toLowerCase();
    if (campaignSource === "home" || !Object.hasOwn(marketNames, market) || market === "ca-fr") {
      market = Object.hasOwn(marketNames, browserMarket) ? browserMarket : "us";
      if (market === "ca") language = browserLocale.language === "fr" ? "fr-CA" : "en-CA";
    }
  }
  const returnURL = demoAnnualLink ? new URL(demoAnnualLink.href) : null;
  if (Object.hasOwn(marketNames, market) && market !== "ca-fr") {
    const url = new URL(demoDestination.href);
    url.pathname = `/${market}/app/id6846756552`;
    returnURL?.searchParams.set("market", market);
    const storeLanguage = market === "ca" && language === "fr-CA"
      ? "fr-CA"
      : regionalStorefronts.get(market)?.language ?? localizedStoreLanguages.get(market);
    url.searchParams.set("l", storeLanguage);
    if (exportsLink) {
      const formatsURL = new URL(exportsLink.href);
      formatsURL.searchParams.set("market", market);
      if (market === "ca") formatsURL.searchParams.set("lang", storeLanguage);
      if (facebookProfileVisit) formatsURL.searchParams.set("source", campaignSource);
      exportsLink.href = formatsURL.href;
    }
    if (market === "ca" && (language === "fr-CA" || language === "en-CA")) {
      returnURL?.searchParams.set("lang", language);
    }
    const annualChannel = demoStore && !fromPress
      ? (directoryCode ?? (campaignSource === "share" ? "share" : campaignSource === "year-story" ? "web" : null))
      : null;
    if (annualChannel) {
      url.searchParams.delete("mt");
      url.searchParams.set("ct", `et_2026_${annualChannel}_${market}`);
      url.searchParams.set("ppid", demoStore.dataset.annualPage);
    }
    if (fromHome) {
      url.searchParams.delete("mt");
      url.searchParams.set("ct", facebookProfileVisit ? "et_fb_profile_demo" : "et_home_demo_web");
    }
    if (fromDemoShare) {
      url.searchParams.delete("mt");
      url.searchParams.set("ct", `et_demo_share_${market}`);
    }
    if (fromPress) {
      const campaignMarket = market === "ca" ? `ca_${storeLanguage === "fr-CA" ? "fr" : "en"}` : market;
      const referrerHost = document.referrer ? new URL(document.referrer).hostname : "";
      const fromIApp4Me = pressDemoStore && !campaignSource && !facebookCampaignVisit &&
        (referrerHost === "iapp4me.com" || referrerHost === "www.iapp4me.com");
      const referralCode = fromIApp4Me ? `et_iapp4me_press_${campaignMarket}` : null;
      url.searchParams.set("ct", referralCode ?? `et_press_demo_${campaignMarket}`);
      const pressBadge = document.querySelector("[data-press-store-badge]");
      if (referralCode && pressBadge) pressBadge.href = url.href;
      const exerciseStore = document.querySelector("[data-press-exercise-store]");
      if (exerciseStore) {
        const exerciseURL = new URL(url);
        exerciseURL.searchParams.set("ct", referralCode ?? `et_press_exercise_${campaignMarket}`);
        exerciseStore.href = exerciseURL.href;
      }
    }
    demoDestination.href = url.href;
  }
  if (directoryCode || campaignSource === "share" || facebookProfileVisit || fromPress) {
    returnURL?.searchParams.set("source", fromPress ? "press" : campaignSource);
  }
  if (fromDemoShare) returnURL?.searchParams.set("source", "share");
  if (demoAnnualLink) demoAnnualLink.href = returnURL.href;
}
let getShareDestination = () => ({});

if (directoryCode || campaignSource === "share" || annualPressVisit) {
  for (const link of document.querySelectorAll("main nav a[lang], main section[lang][id] > h2 > a")) {
    const url = new URL(link.href);
    url.searchParams.set("source", campaignSource);
    link.href = url.href;
  }

  if (localizedStoreLink) {
    const url = new URL(localizedStoreLink.href);
    const campaign = url.searchParams.get("ct");
    if (annualPressVisit) {
      url.searchParams.set("ct", annualPressCode(url));
    } else if (directoryCode) {
      url.searchParams.set("ct", `et_2026_${directoryCode}_${url.pathname.split("/")[1]}`);
    } else if (campaign?.includes("_locale_")) {
      url.searchParams.set("ct", campaign.replace("_locale_", "_localshare_"));
    }
    const localizedGuide = document.querySelector("[data-localized-guide-store]");
    if (localizedGuide && url.href !== localizedStoreLink.href) localizedGuide.href = url.href;
    localizedStoreLink.href = url.href;
  }
}

if (campaignStorefront && primaryStoreLink) {
  const marketLinks = new Map();
  const marketSections = new Map([["us", primaryStoreLink.closest(".intro")]]);
  const browserLocale = new Intl.Locale(navigator.language || "en");
  const defaultCanadianMarket = browserLocale.language === "fr" ? "ca-fr" : "ca";

  for (const link of document.querySelectorAll('main a[href^="https://apps.apple.com/"]')) {
    const url = new URL(link.href);
    if (link === guideStoreLink || link.hasAttribute("data-preview-store") || url.searchParams.has("action")) continue;
    const market = url.pathname.split("/")[1];
    if (!Object.hasOwn(marketNames, market)) continue;
    const section = link.closest("section[lang][id]");
    if (section) marketSections.set(market, section);
    if (annualPressVisit) {
      url.searchParams.set("ct", annualPressCode(url));
    } else if (directoryCode) {
      url.searchParams.set("ct", `et_2026_${directoryCode}_${market}`);
    } else if (campaignSource === "share") {
      const campaign = url.searchParams.get("ct");
      if (link.hasAttribute("data-regional-guide-store")) {
        url.searchParams.set("ct", `et_2026_share_${market}`);
      } else if (campaign?.includes("_web_")) {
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
    const market = campaignStorefront.value;
    const marketSection = marketSections.get(market);
    const regionalGuide = marketSection && location.hash === `#${marketSection.id}`
      ? marketSection.querySelector("[data-regional-guide-store]") : null;
    const downloadURL = new URL(regionalGuide?.href ?? marketLinks.get(market));
    if (annualPressVisit) downloadURL.searchParams.set("ct", annualPressCode(downloadURL));
    const downloadHref = downloadURL.href;
    primaryStoreLink.href = downloadHref;
    for (const link of previewStoreLinks) link.href = downloadHref;
    if (guideStoreLink) {
      const guideURL = new URL(downloadHref);
      if (campaignSource !== "share" && !annualPressVisit && !facebookProfileSeasonCode &&
          !(facebookCampaignVisit && guideStoreLink.dataset.facebookCampaign)) {
        guideURL.searchParams.set("ct", guideStoreLink.dataset.guideStore);
      }
      guideStoreLink.href = guideURL.href;
    }
    if (storefrontReviewLink) {
      const reviewURL = new URL(downloadHref);
      const language = reviewURL.searchParams.get("l");
      reviewURL.search = "";
      reviewURL.searchParams.set("action", "write-review");
      if (language) reviewURL.searchParams.set("l", language);
      storefrontReviewLink.href = reviewURL.href;
    }
    if (standaloneDemoLink) {
      const url = new URL(standaloneDemoLink.href);
      const region = regionalStorefronts.get(campaignStorefront.value);
      const market = region?.country ?? campaignStorefront.value;
      url.searchParams.set("market", market);
      if (market === "ca") url.searchParams.set("lang", region.language);
      else url.searchParams.delete("lang");
      url.searchParams.set("source", directoryCode || campaignSource === "share" || facebookProfileVisit || annualPressVisit
        ? campaignSource : "year-story");
      standaloneDemoLink.href = url.href;
    }
  };
  const getRequestedMarket = () => {
    const market = campaignQuery.get("market");
    if (market === "ca") {
      const language = campaignQuery.get("lang");
      if (language === "fr-CA") return "ca-fr";
      if (language === "en-CA") return "ca";
      return defaultCanadianMarket;
    }
    if (marketLinks.has(market) && market !== "ca-fr") return market;
  };
  const getLinkedMarket = () =>
    [...marketSections].find(([, section]) => "#" + section.id === location.hash)?.[0];
  let marketSelected = false;
  const syncLanguageMarket = () => {
    marketSelected = false;
    const linkedMarket = getLinkedMarket();
    const browserMarket = browserLocale.region?.toLowerCase();
    const defaultMarket = browserMarket === "ca" ? defaultCanadianMarket : browserMarket;
    campaignStorefront.value = linkedMarket ?? getRequestedMarket() ?? (marketLinks.has(defaultMarket) ? defaultMarket : "us");
    setDestination();
  };
  syncLanguageMarket();
  campaignStorefront.addEventListener("change", () => {
    marketSelected = true;
    setDestination();
  });
  window.addEventListener("hashchange", () => {
    if (!marketSelected || getLinkedMarket()) syncLanguageMarket();
  });
  campaignStorefront.closest("[data-storefront-control]").hidden = false;

  getShareDestination = () => {
    // Locale detection is only a default for this visitor, not a setting for recipients.
    const linkedMarket = getLinkedMarket();
    const anchor = linkedMarket ? undefined : document.getElementById(location.hash.slice(1))?.id;
    if (marketSelected || linkedMarket || getRequestedMarket()) {
      const market = campaignStorefront.value;
      const section = anchor ? undefined : marketSections.get(market);
      return { market, section, anchor };
    }
    return { anchor };
  };
}

if (localizedStoreLink) {
  for (const link of previewStoreLinks) link.href = localizedStoreLink.href;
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
    const { market, section, anchor } = getShareDestination();
    const shareAnchor = section?.id ?? anchor ?? sharePanel.dataset.shareAnchor;
    if (shareAnchor) shareURL.hash = shareAnchor;
    shareURL.searchParams.set("source", demoAnnualLink ? "demo-share" : "share");
    if (demoAnnualLink) {
      const demoMarket = new URL(demoAnnualLink.href).searchParams;
      for (const name of ["market", "lang"]) {
        const value = demoMarket.get(name);
        if (value) shareURL.searchParams.set(name, value);
      }
    }
    if (market) {
      const region = regionalStorefronts.get(market);
      shareURL.searchParams.set("market", region?.country ?? market);
      if (region?.country === "ca") shareURL.searchParams.set("lang", region.language);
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
