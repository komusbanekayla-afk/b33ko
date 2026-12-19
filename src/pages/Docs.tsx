import { useState } from 'react';
import { DOCS, docsBundle, BUILD_ID } from '../docs/content';
import { btnSecondary } from '../components/ui';

function renderMd(body: string) {
  return body.split('\n').map((line, i) => {
    if (line.startsWith('# ')) return <h2 key={i} className="mb-2 mt-5 text-xl font-black first:mt-0">{line.slice(2)}</h2>;
    if (line.startsWith('## ')) return <h3 key={i} className="mb-1 mt-4 text-base font-extrabold">{line.slice(3)}</h3>;
    if (line.startsWith('- ')) return <li key={i} className="ml-5 list-disc text-sm leading-relaxed">{line.slice(2)}</li>;
    if (/^\d+\. /.test(line)) return <li key={i} className="ml-5 list-decimal text-sm leading-relaxed">{line.replace(/^\d+\. /, '')}</li>;
    if (line.trim() === '') return <div key={i} className="h-2" />;
    return <p key={i} className="text-sm leading-relaxed">{line}</p>;
  });
}

function downloadText(filename: string, text: string, type = 'text/markdown') {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type }));
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

export default function Docs() {
  const [active, setActive] = useState(DOCS[0].id);
  const doc = DOCS.find((d) => d.id === active)!;
  return (
    <div>
      <h1 className="page-title">Docs & recovery</h1>
      <p className="page-sub">Architecture, API, installation, operations and recovery — {BUILD_ID}. No secrets in any download.</p>
      <div className="mt-4 flex flex-wrap gap-2" role="tablist" aria-label="Documentation">
        {DOCS.map((d) => (
          <button key={d.id} role="tab" aria-selected={active === d.id} onClick={() => setActive(d.id)} className={`rounded-full px-4 py-2 text-sm font-bold ${active === d.id ? 'bg-[#141414] text-[#FFC800]' : 'bg-white border border-[#e0d7c6]'}`}>{d.title}</button>
        ))}
      </div>
      <article className="card mt-4" aria-label={doc.title}>{renderMd(doc.body)}</article>
      <div className="card mt-4 flex flex-wrap gap-2" aria-label="Downloads">
        <button className={btnSecondary} onClick={() => downloadText(`b33ko-docs-${BUILD_ID}.md`, `# B33KO docs bundle (${BUILD_ID})\n` + docsBundle())}>Download docs bundle (.md)</button>
        <a className={btnSecondary} href="/downloads/001_init.sql" download>Download migration SQL</a>
        <a className={btnSecondary} href="/downloads/env.example.txt" download>Download .env template</a>
        <a className={btnSecondary} href="/downloads/b33ko-hark-suite.zip" download>Download Python suite ZIP</a>
        <a className={btnSecondary} href="/downloads/b33ko-build-report.pdf" download>Download build report (PDF)</a>
      </div>
    </div>
  );
}
