import { useEffect, useMemo, useRef, useState } from "react";
import { marked } from "marked";

/* The Rules tab shows RULES.md from the repository, with its Parameters section regenerated from the code.
   The Research tab uses the same page for RESEARCH.md: its contents list also shows the questions (### headings),
   and the download button sits above the contents. */
const slug = (t) =>
  t
    .toLowerCase()
    .replace(/<[^>]+>/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");

export default function Rules({ markdown, source = "RULES.md", emptyTitle = "Rules", tocDepth = 2, children = null }) {
  const bodyRef = useRef(null);
  const [active, setActive] = useState(null);

  const { html, toc, updated } = useMemo(() => {
    const src = markdown || `# ${emptyTitle}\n\nThe document has not loaded yet.`;
    const tokens = marked.lexer(src);
    const toc = tokens
      .filter((t) => t.type === "heading" && t.depth >= 2 && t.depth <= tocDepth)
      .map((t) => ({ text: t.text.replace(/\*\*/g, ""), id: slug(t.text), depth: t.depth }));
    const log = src.split(/^## .*Change log.*$/m)[1] || "";
    const m = log.match(/^\*\*([^*]+)\*\*/m);
    return { html: marked.parser(tokens), toc, updated: m ? m[1] : null };
  }, [markdown]);

  // give headings stable ids for the contents list, and open external links in a new tab
  useEffect(() => {
    const root = bodyRef.current;
    if (!root) return;
    root.querySelectorAll("h2, h3").forEach((h) => (h.id = slug(h.textContent)));
    root.querySelectorAll("a[href^='http']").forEach((a) => {
      a.target = "_blank";
      a.rel = "noopener noreferrer";
    });
  }, [html]);

  const go = (id) => {
    const el = bodyRef.current?.querySelector(`#${CSS.escape(id)}`);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
      setActive(id);
    }
  };

  return (
    <div className="rules-page">
      <aside className={`rules-toc${tocDepth > 2 ? " deep" : ""}`} aria-label="Contents">
        {children}
        <p className="rules-toc-title">Contents</p>
        <ol>
          {toc.map((t) => (
            <li key={t.id} className={t.depth > 2 ? "sub" : ""}>
              <button type="button" className={active === t.id ? "on" : ""} onClick={() => go(t.id)}>
                {t.text}
              </button>
            </li>
          ))}
        </ol>
        {updated && <p className="rules-updated">Last change: {updated}</p>}
        <p className="rules-src">
          Source: <a href={`https://github.com/Nhanna234/RS-on-Nifty/blob/main/${source}`} target="_blank" rel="noopener noreferrer">{source}</a> in the repository.
        </p>
      </aside>
      <article className="rules-body panel" ref={bodyRef} dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  );
}
