import React, { useEffect, useRef, useState } from 'react';
import { Sparkles, Send, Download, FileText, Check, RotateCcw, LoaderCircle, MessageSquare, Eye, ShieldCheck, X, BriefcaseBusiness, GraduationCap, CircleHelp } from 'lucide-react';

const STORAGE_KEY = 'folio.resume.v1';
const emptyResume = { name: '', title: '', email: '', phone: '', location: '', links: [], summary: '', experience: [], education: [], skills: [], projects: [], certifications: [] };
const greeting = { role: 'assistant', content: "Hi, I’m your resume partner. Let’s turn your experience into a story that opens doors.\n\nWhat’s your name, and what kind of role are you looking for?" };
const freshState = () => ({ resume: { ...emptyResume }, messages: [greeting] });
function loadSaved() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (!data || !data.resume || !Array.isArray(data.messages) || !data.messages.length) return freshState();
    for (const [key, value] of Object.entries(emptyResume)) {
      if (Array.isArray(value) ? !Array.isArray(data.resume[key]) : typeof data.resume[key] !== 'string') return freshState();
    }
    if (!data.messages.every(m => ['user', 'assistant'].includes(m.role) && typeof m.content === 'string')) return freshState();
    if (!data.resume.experience.every(e => e && ['role', 'company', 'location', 'dates'].every(k => typeof e[k] === 'string') && Array.isArray(e.bullets) && e.bullets.every(b => typeof b === 'string'))) return freshState();
    if (!data.resume.education.every(e => e && ['degree', 'institution', 'dates', 'details'].every(k => typeof e[k] === 'string'))) return freshState();
    if (!data.resume.projects.every(e => e && typeof e.name === 'string' && typeof e.link === 'string' && Array.isArray(e.bullets) && e.bullets.every(b => typeof b === 'string'))) return freshState();
    if (!['skills', 'links', 'certifications'].every(k => data.resume[k].every(v => typeof v === 'string'))) return freshState();
    return { resume: data.resume, messages: data.messages };
  } catch { return freshState(); }
}
async function request(path, body) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 145000);
  try {
    const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: controller.signal });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'This request could not be completed. Please try again.');
    }
    return response;
  } catch (error) {
    if (error.name === 'AbortError') throw new Error('The request timed out. Your draft is safe; please retry.');
    if (error instanceof TypeError) throw new Error('Cannot reach the backend. Start FastAPI on port 8000 and try again.');
    throw error;
  } finally { clearTimeout(timeout); }
}

function Section({ title, children }) {
  return <section className="resume-section"><h3>{title}</h3>{children}</section>;
}

function ResumePreview({ resume: r }) {
  const blank = !r.name && !r.summary && !r.experience.length && !r.education.length && !r.skills.length && !r.projects.length && !r.certifications.length;
  return <article className={`resume-paper ${blank ? 'is-empty' : ''}`} aria-label="Resume preview">
    <header className="resume-header">
      <h2>{r.name || 'Your name'}</h2>
      <p className="resume-title">{r.title || (blank ? 'Your next chapter starts here' : '')}</p>
      <p className="resume-contact">{[r.email, r.phone, r.location, ...r.links].filter(Boolean).join('  ·  ')}</p>
    </header>
    {blank ? <div className="empty-preview">
      <div className="placeholder-section"><span>PROFILE</span><i/><i/><i className="short"/></div>
      <div className="placeholder-section"><span>EXPERIENCE</span><i className="medium"/><i/><i/><i className="short"/></div>
      <div className="placeholder-section"><span>EDUCATION & SKILLS</span><i/><i className="medium"/></div>
      <div className="preview-note"><Sparkles size={19}/><strong>A little conversation.<br/>A great first impression.</strong><p>Your resume takes shape here as we chat.<br/>No forms. No blank-page anxiety.</p></div>
    </div> : <>
      {r.summary && <Section title="Profile"><p>{r.summary}</p></Section>}
      {!!r.experience.length && <Section title="Experience">{r.experience.map((e, i) => <div className="resume-entry" key={i}><div className="entry-heading"><h4>{[e.role, e.company].filter(Boolean).join(' | ')}</h4><span>{e.dates}</span></div>{e.location && <p className="entry-meta">{e.location}</p>}<ul>{e.bullets.map((b, j) => <li key={j}>{b}</li>)}</ul></div>)}</Section>}
      {!!r.education.length && <Section title="Education">{r.education.map((e, i) => <div className="resume-entry" key={i}><div className="entry-heading"><h4>{e.degree}</h4><span>{e.dates}</span></div><p className="entry-meta">{e.institution}</p>{e.details && <p>{e.details}</p>}</div>)}</Section>}
      {!!r.skills.length && <Section title="Skills"><p>{r.skills.join(' · ')}</p></Section>}
      {!!r.projects.length && <Section title="Projects">{r.projects.map((e, i) => <div className="resume-entry" key={i}><h4>{e.name}</h4>{e.link && <p className="entry-meta">{e.link}</p>}<ul>{e.bullets.map((b, j) => <li key={j}>{b}</li>)}</ul></div>)}</Section>}
      {!!r.certifications.length && <Section title="Certifications"><ul>{r.certifications.map((c, i) => <li key={i}>{c}</li>)}</ul></Section>}
    </>}
  </article>;
}

export default function App() {
  const [state, setState] = useState(loadSaved);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [storageError, setStorageError] = useState(false);
  const [download, setDownload] = useState('');
  const [tab, setTab] = useState('chat');
  const [resetOpen, setResetOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const bottom = useRef(null);
  const textArea = useRef(null);
  const lock = useRef(false);
  const { resume, messages } = state;
  const pending = messages.at(-1)?.role === 'user';
  useEffect(() => {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); setStorageError(false); }
    catch { setStorageError(true); }
  }, [state]);
  useEffect(() => { bottom.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }); }, [messages, busy]);
  useEffect(() => { fetch('/api/health').then(r => r.ok ? r.json() : null).then(setHealth).catch(() => setHealth(null)); }, []);
  useEffect(() => {
    if (!resetOpen) return;
    const onKey = e => { if (e.key === 'Escape') setResetOpen(false); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [resetOpen]);
  async function send(text = input, retry = false) {
    if (lock.current || (!retry && (!text.trim() || pending))) return;
    lock.current = true;
    const nextMessages = retry ? messages : [...messages, { role: 'user', content: text.trim() }];
    if (!retry) { setState(prev => ({ ...prev, messages: nextMessages })); setInput(''); }
    setBusy(true); setError('');
    try {
      const response = await request('/api/chat', { resume, messages: nextMessages });
      const data = await response.json();
      setState({ resume: data.resume, messages: [...nextMessages, { role: 'assistant', content: data.reply }] });
      setHealth({ status: 'ok', ai_configured: true });
    } catch (e) { setError(e.message); }
    finally { lock.current = false; setBusy(false); }
  }
  async function exportFile(format) {
    if (download) return;
    setDownload(format); setError('');
    try {
      const response = await request(`/api/export/${format}`, { resume });
      const url = URL.createObjectURL(await response.blob());
      const a = document.createElement('a');
      a.href = url; a.download = `${resume.name.replace(/[^a-z0-9 -]/gi, '').trim() || 'My'} Resume.${format}`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
    } catch (e) { setError(e.message); }
    finally { setDownload(''); }
  }
  const collected = [Boolean(resume.name), Boolean(resume.email || resume.phone), Boolean(resume.experience.length || resume.projects.length), Boolean(resume.education.length), Boolean(resume.skills.length)];
  return <div className="app">
    <header className="topbar">
      <a className="brand" href="/" aria-label="Folio home"><span className="brand-mark"><FileText size={22}/></span>folio<span className="brand-period">.</span></a>
      <span className="brand-caption">A better way to tell your story</span>
      <div className="top-actions"><span className={`save-status ${storageError ? 'warning' : ''}`}><ShieldCheck size={15}/>{storageError ? 'Browser storage unavailable' : 'Saved on this browser'}</span><button className="icon-button reset" title="Start a new resume" aria-label="Start a new resume" disabled={busy || !!download} onClick={() => setResetOpen(true)}><RotateCcw size={17}/></button></div>
    </header>
    <main className="workspace">
      <div className="mobile-tabs"><button className={tab === 'chat' ? 'active' : ''} onClick={() => setTab('chat')}><MessageSquare size={16}/> Conversation</button><button className={tab === 'preview' ? 'active' : ''} onClick={() => setTab('preview')}><Eye size={16}/> Resume preview</button></div>
      <section className={`chat-panel ${tab === 'chat' ? 'mobile-active' : ''}`}>
        <div className="chat-heading"><div className="eyebrow"><Sparkles size={14}/> YOUR PERSONAL RESUME PARTNER</div><h1>Good stories start<br/>with a conversation.</h1><p>You bring the experience. We’ll find the words.</p></div>
        <div className="chat-toolbar"><div><span className="assistant-avatar"><Sparkles size={16}/></span><strong>Folio assistant</strong></div><span>Here to help</span></div>
        <div className="messages" role="log" aria-label="Resume conversation" aria-live="polite">
          <div className="conversation-date">LET’S BUILD SOMETHING GREAT</div>
          {messages.map((message, index) => <div className={`message ${message.role}`} key={index}>{message.role === 'assistant' && <div className="message-icon"><Sparkles size={15}/></div>}<div><span className="message-author">{message.role === 'assistant' ? 'Folio' : 'You'}</span><div className="bubble">{message.content}</div></div></div>)}
          {busy && <div className="thinking"><LoaderCircle size={15} className="spin"/> Shaping your story…</div>}
          {messages.length === 1 && <div className="starter-chips"><button onClick={() => send('I am looking for my first job. Help me get started.')}><GraduationCap size={15}/> My first resume</button><button onClick={() => send('I have professional experience and want to update my resume.')}><BriefcaseBusiness size={15}/> A fresh start</button></div>}
          <div ref={bottom}/>
        </div>
        {pending && !busy && <div className="retry-bar"><span>Your last message is waiting for a reply.</span><button onClick={() => send('', true)}>Retry</button><button onClick={() => { setInput(messages.at(-1).content); setState(s => ({ ...s, messages: s.messages.slice(0, -1) })); setError(''); }}>Edit</button></div>}
        <div className="composer-area">
          <form className="composer" onSubmit={e => { e.preventDefault(); send(); }}>
            <textarea ref={textArea} value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(); } }} placeholder="Tell me a little about yourself…" aria-label="Message your resume assistant" maxLength={12000} rows={3} disabled={busy || pending}/>
            <div className="composer-bottom"><span>Just chat. We’ll handle the structure.</span><button className="send-button" type="submit" disabled={!input.trim() || busy || pending} aria-label="Send message">{busy ? <LoaderCircle size={17} className="spin"/> : <Send size={17}/>}</button></div>
          </form>
          <p className="privacy-note"><ShieldCheck size={12}/> Saved locally · Sent to OpenAI only when you chat</p>
          {health && !health.ai_configured && <p className="config-note">One-time setup: add your OpenAI key to backend/.env to start chatting.</p>}
        </div>
      </section>
      <section className={`preview-panel ${tab === 'preview' ? 'mobile-active' : ''}`}>
        <div className="preview-toolbar"><div><span className="eyebrow">THE NEXT CHAPTER</span><h2>Your resume <span className="live-badge">Live preview</span></h2></div><div className="export-buttons"><button disabled={!resume.name.trim() || busy || !!download} onClick={() => exportFile('docx')} title="Download editable Word document">{download === 'docx' ? <LoaderCircle className="spin" size={16}/> : <FileText size={16}/>} DOCX</button><button className="primary" disabled={!resume.name.trim() || busy || !!download} onClick={() => exportFile('pdf')}>{download === 'pdf' ? <LoaderCircle className="spin" size={16}/> : <Download size={16}/>} Download PDF</button></div></div>
        <div className="resume-progress"><span>YOUR STORY SO FAR</span><div>{['About you', 'Contact', 'Experience', 'Education', 'Skills'].map((label, i) => <span className={collected[i] ? 'done' : ''} key={label}><span className="progress-check">{collected[i] ? <Check size={11}/> : null}</span>{label}</span>)}</div></div>
        <div className="paper-scroll"><div className="paper-label"><span>THE CLASSIC</span><span>Clean. Confident. Yours.</span></div><ResumePreview resume={resume}/><div className="paper-footer"><CircleHelp size={14}/><span>Want to change something? Tell Folio in the chat.<br/>Downloads use A4 pages and flow onto additional pages as needed.</span></div></div>
      </section>
    </main>
    {error && <div className="error-toast" role="alert"><span>{error}</span><button aria-label="Dismiss error" onClick={() => setError('')}><X size={18}/></button></div>}
    {resetOpen && <div className="modal-backdrop"><div className="modal" role="alertdialog" aria-modal="true" aria-labelledby="reset-title" onKeyDown={e => { if (e.key === 'Tab') { e.preventDefault(); const buttons = e.currentTarget.querySelectorAll('button'); (document.activeElement === buttons[0] ? buttons[1] : buttons[0]).focus(); } }}><div className="modal-icon"><RotateCcw size={24}/></div><h2 id="reset-title">Start a new chapter?</h2><p>This clears your current resume and chat from this browser. Download a copy first if you want to keep it.</p><div><button autoFocus onClick={() => setResetOpen(false)}>Keep working</button><button className="primary" onClick={() => { setState(freshState()); setInput(''); setError(''); setResetOpen(false); }}>Start fresh</button></div></div></div>}
  </div>;
}
