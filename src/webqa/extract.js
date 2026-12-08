() => {
  const clean = (v) => (v == null ? "" : String(v).trim());
  const meta = (sel, attr) => {
    const el = document.querySelector(sel);
    return el ? clean(el.getAttribute(attr)) : "";
  };
  const RM = /prefers-reduced-motion/i;
  const unreadable = [];
  let reduced = false;

  const walkRules = (rules) => {
    for (const rule of Array.from(rules)) {
      const cond = clean(rule.conditionText) + " " + clean(rule.media && rule.media.mediaText);
      if (RM.test(cond)) reduced = true;
      if (rule.styleSheet) walkSheet(rule.styleSheet);
      if (rule.cssRules) walkRules(rule.cssRules);
    }
  };
  const walkSheet = (sheet) => {
    if (sheet.media && RM.test(sheet.media.mediaText)) reduced = true;
    let rules = null;
    try {
      rules = sheet.cssRules;
    } catch (e) {
      if (sheet.href) unreadable.push(sheet.href);
      return;
    }
    walkRules(rules);
  };
  for (const sheet of Array.from(document.styleSheets)) walkSheet(sheet);
  for (const link of document.querySelectorAll("link[media]")) {
    if (RM.test(link.getAttribute("media") || "")) reduced = true;
  }

  const imgs = Array.from(document.querySelectorAll("img"));
  const noAlt = imgs.filter((i) => !i.hasAttribute("alt"));
  return {
    title: clean(document.title),
    description: meta('meta[name="description"]', "content"),
    canonical: meta('link[rel="canonical"]', "href"),
    og: {
      title: meta('meta[property="og:title"]', "content"),
      description: meta('meta[property="og:description"]', "content"),
      image: meta('meta[property="og:image"]', "content"),
      url: meta('meta[property="og:url"]', "content"),
    },
    h1_count: document.querySelectorAll("h1").length,
    h1_visible: [...document.querySelectorAll("h1")].filter((e) => e.checkVisibility()).length,
    img_total: imgs.length,
    img_no_alt: noAlt.slice(0, 20).map((i) => i.getAttribute("src") || ""),
    img_no_alt_count: noAlt.length,
    reduced_motion: reduced,
    unreadable_sheets: unreadable,
  };
}
