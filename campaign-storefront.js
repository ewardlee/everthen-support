const campaignStorefront = document.querySelector("[data-storefront]");
const primaryStoreLink = document.querySelector(".intro .store-badge");

if (campaignStorefront && primaryStoreLink) {
  const marketNames = {
    us: "United States",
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
  const fromGetIndieApps = location.pathname.endsWith("/my-2026-story/")
    && new URLSearchParams(location.search).get("source") === "get-indie-apps";

  for (const link of document.querySelectorAll('main a[href^="https://apps.apple.com/"]')) {
    const url = new URL(link.href);
    const market = url.pathname.split("/")[1];
    if (!Object.hasOwn(marketNames, market)) continue;
    if (fromGetIndieApps) {
      url.searchParams.set("ct", "et_2026_getindieapps_" + market);
      link.href = url.href;
    }
    marketLinks.set(market, url.href);
  }

  for (const [market, name] of Object.entries(marketNames)) {
    if (marketLinks.has(market)) campaignStorefront.add(new Option(name, market));
  }

  // A browser region is a starting choice. The visitor can choose a different store.
  const browserMarket = new Intl.Locale(navigator.language).region?.toLowerCase();
  campaignStorefront.value = marketLinks.has(browserMarket) ? browserMarket : "us";
  const setDestination = () => {
    primaryStoreLink.href = marketLinks.get(campaignStorefront.value);
  };
  setDestination();
  campaignStorefront.addEventListener("change", setDestination);
  campaignStorefront.closest("[data-storefront-control]").hidden = false;
}
