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
  const marketSections = new Map([["us", primaryStoreLink.closest(".intro")]]);
  const campaignSource = new URLSearchParams(location.search).get("source");
  const fromGetIndieApps = location.pathname.endsWith("/my-2026-story/")
    && campaignSource === "get-indie-apps";

  for (const link of document.querySelectorAll('main a[href^="https://apps.apple.com/"]')) {
    const url = new URL(link.href);
    const market = url.pathname.split("/")[1];
    if (!Object.hasOwn(marketNames, market)) continue;
    const section = link.closest("section[lang][id]");
    if (section) marketSections.set(market, section);
    if (fromGetIndieApps) {
      url.searchParams.set("ct", "et_2026_getindieapps_" + market);
    } else if (campaignSource === "share") {
      const campaign = url.searchParams.get("ct");
      if (campaign?.includes("_web_")) {
        url.searchParams.set("ct", campaign.replace("_web_", "_share_"));
      }
    }
    if (url.href !== link.href) link.href = url.href;
    marketLinks.set(market, url.href);
  }

  for (const [market, name] of Object.entries(marketNames)) {
    if (marketLinks.has(market)) campaignStorefront.add(new Option(name, market));
  }

  // A localized campaign link takes precedence over the browser's default region.
  const setDestination = () => {
    primaryStoreLink.href = marketLinks.get(campaignStorefront.value);
  };
  const syncLanguageMarket = () => {
    const linkedMarket = [...marketSections].find(([, section]) => "#" + section.id === location.hash)?.[0];
    const browserMarket = new Intl.Locale(navigator.language).region?.toLowerCase();
    campaignStorefront.value = linkedMarket ?? (marketLinks.has(browserMarket) ? browserMarket : "us");
    setDestination();
  };
  syncLanguageMarket();
  campaignStorefront.addEventListener("change", setDestination);
  window.addEventListener("hashchange", syncLanguageMarket);
  campaignStorefront.closest("[data-storefront-control]").hidden = false;

  const sharePanel = document.querySelector("[data-share-panel]");
  if (sharePanel) {
    const shareButton = sharePanel.querySelector("button");
    const shareStatus = sharePanel.querySelector("[role=status]");
    const manualLink = sharePanel.querySelector("input");
    const nativeShare = typeof navigator.share === "function";
    shareButton.textContent = nativeShare ? "Share this page" : "Copy page link";
    sharePanel.hidden = false;

    shareButton.addEventListener("click", async () => {
      const canonical = document.querySelector('link[rel="canonical"]');
      const shareURL = new URL(canonical.href);
      const section = marketSections.get(campaignStorefront.value);
      if (section) shareURL.hash = section.id;
      shareURL.searchParams.set("source", "share");
      const title = section?.querySelector("h2")?.textContent ?? document.querySelector("h1").textContent;
      manualLink.hidden = true;
      shareStatus.textContent = "";

      try {
        if (nativeShare) {
          await navigator.share({ title, url: shareURL.href });
        } else {
          await navigator.clipboard.writeText(shareURL.href);
          shareStatus.textContent = "Link copied.";
        }
      } catch (error) {
        if (error.name === "AbortError") return;
        manualLink.value = shareURL.href;
        manualLink.hidden = false;
        manualLink.select();
        shareStatus.textContent = "Copy the selected link to share it.";
      }
    });
  }
}
