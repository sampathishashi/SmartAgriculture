import React, { useState, useEffect, useRef, useCallback } from "react";
import { Chart, LineController, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend } from "chart.js";
import { api, session } from "./api.js";
Chart.register(LineController, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend);

/* ---------- small helpers ---------- */
const MsgCtx = React.createContext(() => {});
const useMsg = () => React.useContext(MsgCtx);
function useLoad(path, deps = []) {
  const [data, setData] = useState(null); const msg = useMsg();
  const load = useCallback(() => api(path).then(setData).catch(e => msg(e.message, true)), [path]);
  useEffect(() => { load(); }, [load, ...deps]);
  return [data, load];
}
function Form({ fields, onSubmit, submit = "Save", initial = {} }) {
  const [v, setV] = useState(initial); const msg = useMsg();
  const set = (k, val) => setV(p => ({ ...p, [k]: val }));
  return (
    <form onSubmit={async e => { e.preventDefault(); try { await onSubmit(v); } catch (err) { msg(err.message, true); } }}>
      <div className="grid">
        {fields.map(f => (
          <div key={f.name}><label htmlFor={f.name}>{f.label}</label>
            {f.options ? (
              <select id={f.name} required={f.required !== false} value={v[f.name] ?? ""} onChange={e => set(f.name, e.target.value)}>
                <option value="">Select…</option>{f.options.map(o => <option key={o.v ?? o} value={o.v ?? o}>{o.l ?? o}</option>)}
              </select>
            ) : f.type === "textarea" ? <textarea id={f.name} rows={2} value={v[f.name] ?? ""} onChange={e => set(f.name, e.target.value)} />
            : <input id={f.name} type={f.type || "text"} step="any" required={f.required !== false && f.type !== "checkbox"} value={v[f.name] ?? ""}
                onChange={e => set(f.name, f.type === "number" ? (e.target.value === "" ? "" : Number(e.target.value)) : e.target.value)} />}
          </div>))}
      </div>
      <p><button type="submit">{submit}</button></p>
    </form>);
}
const Tag = ({ s }) => <span className={"tag " + (s || "").split(" ")[0]}>{s}</span>;
function Table({ rows, cols, actions }) {
  if (!rows) return <p className="muted">Loading…</p>;
  if (!rows.length) return <p className="muted">Nothing here yet.</p>;
  return <div style={{ overflowX: "auto" }}><table><thead><tr>{cols.map(c => <th key={c[0]}>{c[1]}</th>)}{actions && <th />}</tr></thead>
    <tbody>{rows.map(r => <tr key={r.id}>{cols.map(c => <td key={c[0]}>{c[0] === "status" ? <Tag s={r.status} /> : String(r[c[0]] ?? "")}</td>)}{actions && <td>{actions(r)}</td>}</tr>)}</tbody></table></div>;
}
const SOIL_FIELDS = [["N", "Nitrogen (N)"], ["P", "Phosphorus (P)"], ["K", "Potassium (K)"], ["ph", "Soil pH"], ["temperature", "Temperature °C"], ["humidity", "Humidity %"], ["rainfall", "Rainfall mm"]]
  .map(([name, label]) => ({ name, label, type: "number" })).concat([{ name: "soil_type", label: "Soil type", options: ["Loamy", "Clay", "Sandy", "Silty", "Red", "Black"], required: false }, { name: "remarks", label: "Remarks", required: false }]);

/* ---------- auth ---------- */
function Auth({ onAuth }) {
  const [mode, setMode] = useState("login"); const msg = useMsg();
  const profileFields = { farmer: ["village", "district", "state", "land_area"], seller: ["address", "business_name"], buyer: ["address", "buyer_type"],
    agent: ["service_area", "experience", "qualification"], company: ["company_name", "address", "business_type"] };
  return (<main className="auth-page"><div className="auth-card">
    <aside className="auth-brand">
      <div className="brand-mark" aria-hidden="true">SA</div>
      <div>
        <p className="eyebrow">Grow smarter</p>
        <h2>One platform for better farming.</h2>
        <p>Manage soil, crops, market activity and agricultural partners in one place.</p>
      </div>
      <div className="brand-stats"><span><b>6</b> user roles</span><span><b>ML</b> recommendations</span></div>
    </aside>
    <section className="auth-panel">
      <p className="eyebrow">{mode === "login" ? "Welcome back" : "Join the platform"}</p>
      <h2>{mode === "login" ? "Sign in to your account" : "Create your account"}</h2>
      {mode === "login" ? <Form submit="Sign in" fields={[{ name: "email", label: "Email", type: "email" }, { name: "password", label: "Password", type: "password" }]}
        onSubmit={async v => { const r = await api("/api/auth/login", "POST", v); session.set(r.token); onAuth(r.user); }} />
      : <RegisterForm profileFields={profileFields} onDone={m => { msg(m); setMode("login"); }} />}
      <button className="ghost auth-switch" onClick={() => setMode(mode === "login" ? "register" : "login")}>{mode === "login" ? "New here? Create an account" : "Have an account? Sign in"}</button>
      {mode === "login" && <p className="muted auth-note">Admin account credentials are configured by the administrator.</p>}
    </section>
  </div></main>);
}
function RegisterForm({ profileFields, onDone }) {
  const [role, setRole] = useState("farmer");
  const fields = [{ name: "name", label: "Full name" }, { name: "email", label: "Email", type: "email" }, { name: "phone", label: "Mobile number" },
    { name: "password", label: "Password (min 6)", type: "password" }, ...profileFields[role].map(n => ({ name: n, label: n.replace("_", " "), type: n === "land_area" ? "number" : "text", required: false }))];
  return (<><label htmlFor="role">I am a</label>
    <select id="role" value={role} onChange={e => setRole(e.target.value)}>{Object.keys(profileFields).map(r => <option key={r}>{r}</option>)}</select>
    <Form key={role} fields={fields} submit="Create account" onSubmit={async v => {
      const { name, email, phone, password, ...profile } = v;
      const r = await api("/api/auth/register", "POST", { name, email, phone: phone || "", password, role, profile }); onDone(r.message); }} /></>);
}

/* ---------- shared panels ---------- */
function Notifications() {
  const [n, load] = useLoad("/api/notifications");
  return (<div className="card"><div className="row"><h3>Notifications</h3><button className="ghost" onClick={() => api("/api/notifications/read", "POST").then(load)}>Mark all read</button></div>
    {n?.length ? n.map(x => <p key={x.id} style={{ fontWeight: x.read ? 400 : 700 }}>{x.message} <span className="muted">{x.timestamp}</span></p>) : <p className="muted">No notifications.</p>}</div>);
}
function PriceChart({ crop }) {
  const ref = useRef(); const [rows] = useLoad("/api/market/prices?crop=" + crop, [crop]);
  useEffect(() => {
    if (!rows?.length || !ref.current) return;
    const dates = [...new Set(rows.map(r => r.date))]; const markets = [...new Set(rows.map(r => r.market))];
    const colors = ["#1f5f4a", "#b98a1f", "#5b7fa6", "#a63d2f"];
    const ch = new Chart(ref.current, { type: "line", data: { labels: dates, datasets: markets.map((m, i) => ({ label: m + " (" + rows.find(r => r.market === m).location + ")",
      data: dates.map(d => rows.find(r => r.market === m && r.date === d)?.price ?? null), borderColor: colors[i % 4], tension: .25 })) },
      options: { plugins: { legend: { position: "bottom" } }, scales: { y: { title: { display: true, text: "₹ per quintal" } } } } });
    return () => ch.destroy();
  }, [rows]);
  const latest = rows ? Object.values(Object.fromEntries(rows.map(r => [r.market, r]))) : [];
  const best = latest.sort((a, b) => b.price - a.price)[0];
  return (<div><canvas ref={ref} height="110" />{best && <p>Highest latest quote: <b>{best.market} ({best.location}) – ₹{best.price}/quintal</b></p>}
    {rows?.some(r => r.sample) && <p className="muted">Showing SAMPLE prices. Admin can add real mandi prices from the Admin → Market data tab.</p>}</div>);
}
function Enquiries({ role }) {
  const [rows, load] = useLoad("/api/enquiries"); const msg = useMsg(); const [counter, setCounter] = useState({});
  const act = (id, action, counter_price) => api(`/api/enquiries/${id}/respond`, "POST", { action, counter_price }).then(() => { msg("Updated"); load(); }).catch(e => msg(e.message, true));
  return (<div className="card"><h3>Quotations & negotiation</h3>
    <Table rows={rows} cols={[["crop", "Crop"], ["buyer_name", "Buyer"], ["quantity_quintals", "Qty (q)"], ["seller_price", "Asking ₹"], ["offered_price", "Current offer ₹"], ["status", "Status"]]}
      actions={r => ["Pending", "Negotiation"].includes(r.status) && (<div className="row">
        <button onClick={() => act(r.id, "accept")}>Accept</button><button className="warn" onClick={() => act(r.id, "reject")}>Reject</button>
        <input style={{ width: 90 }} type="number" placeholder="Counter ₹" value={counter[r.id] || ""} onChange={e => setCounter({ ...counter, [r.id]: e.target.value })} />
        <button className="ghost" onClick={() => counter[r.id] && act(r.id, "counter", Number(counter[r.id]))}>Counter</button></div>)} /></div>);
}
function Orders() { const [rows] = useLoad("/api/orders"); return <div className="card"><h3>Orders</h3><Table rows={rows} cols={[["crop", "Crop"], ["quantity_quintals", "Qty (q)"], ["agreed_price", "Agreed ₹/q"], ["status", "Status"], ["created_at", "Created"]]} />
  <p className="muted">Pickup, handover and payment are coordinated directly between the parties; online payment is not part of this version.</p></div>; }

/* ---------- farmer ---------- */
function FarmerSoil() {
  const [agents] = useLoad("/api/agents"); const [bk, loadB] = useLoad("/api/soil/bookings"); const [rep, loadR] = useLoad("/api/soil/reports"); const msg = useMsg(); const [manual, setManual] = useState(false);
  return (<><div className="card"><h3>Soil test</h3>
    <div className="row"><button className={manual ? "ghost" : ""} onClick={() => setManual(false)}>Book an agent</button><button className={manual ? "" : "ghost"} onClick={() => setManual(true)}>Enter soil values myself</button></div>
    {manual ? <Form key="m" fields={SOIL_FIELDS} submit="Save soil record" onSubmit={async v => { await api("/api/soil/book", "POST", { manual: v }); msg("Soil record saved"); loadR(); }} />
      : <Form key="b" submit="Send booking" fields={[{ name: "agent_id", label: "Agent", options: (agents || []).map(a => ({ v: a.id, l: `${a.name} – ${a.service_area}` })) }, { name: "location", label: "Farm location" },
        { name: "land_area", label: "Land area (acres)", type: "number" }, { name: "date", label: "Appointment date", type: "date" }]}
        onSubmit={async v => { await api("/api/soil/book", "POST", v); msg("Booking sent. Wait for the agent's visit."); loadB(); }} />}</div>
    <div className="card"><h3>My bookings</h3><Table rows={bk} cols={[["date", "Date"], ["location", "Location"], ["status", "Status"]]} /></div>
    <div className="card"><h3>Soil reports</h3><Table rows={rep} cols={[["created_at", "Date"], ["source", "Source"], ["N", "N"], ["P", "P"], ["K", "K"], ["ph", "pH"], ["temperature", "°C"], ["humidity", "%"], ["rainfall", "mm"]]} /></div></>);
}
function FarmerRecommend({ goFarming }) {
  const [rep] = useLoad("/api/soil/reports"); const [res, setRes] = useState(null); const [rid, setRid] = useState(""); const msg = useMsg();
  return (<div className="card"><h3>Crop recommendation</h3>
    <label htmlFor="rid">Soil report</label><select id="rid" value={rid} onChange={e => setRid(e.target.value)}><option value="">Select…</option>{(rep || []).map(r => <option key={r.id} value={r.id}>{r.created_at} ({r.source})</option>)}</select>
    <p><button disabled={!rid} onClick={() => api("/api/crop/recommend", "POST", { report_id: rid }).then(setRes).catch(e => msg(e.message, true))}>Get recommendation</button></p>
    {res && <Table rows={res.top.map(t => ({ id: t.crop, ...t, confidence: (t.confidence * 100).toFixed(1) + "%" }))} cols={[["crop", "Crop"], ["confidence", "Model confidence"]]}
      actions={r => <button onClick={() => api("/api/cycle/start", "POST", { crop: r.crop, report_id: rid }).then(() => { msg(r.crop + " farming started"); goFarming(); }).catch(e => msg(e.message, true))}>Start farming</button>} />}
    <p className="muted">Recommendations come from the trained model, not fixed values. See ml/model_report.json for the evaluation of the model you trained.</p></div>);
}
function FarmerFarming() {
  const [cy, load] = useLoad("/api/cycle"); const msg = useMsg();
  return (<>{cy?.length === 0 && <div className="card">No active farming. Get a recommendation and start a crop.</div>}
    {(cy || []).map(c => (<div className="card" key={c.id}><h3>{c.crop} <Tag s={c.status} /></h3><p className="muted">Started {c.start_date} · Week {Math.min(c.current_week, c.total_weeks)} of {c.total_weeks}</p>
      <div className="weeks">{c.weeks.filter(w => w.status !== "Upcoming").map(w => (<div className={"week " + w.status} key={w.week}>
        <b>Week {w.week}</b> <Tag s={w.status} />
        {w.guidance && <><p><i>{w.guidance.stage}</i></p><ul>{w.guidance.activities.map((a, i) => <li key={i}>{a}</li>)}</ul></>}
        {w.status === "Locked" && <p className="muted">Submit the previous week's progress to unlock this week.</p>}
        {w.status === "Due" && c.status === "Active" && <Form submit={`Submit week ${w.week}`} fields={[{ name: "condition", label: "Crop condition", options: ["Good", "Average", "Poor"] }, { name: "plant_height_cm", label: "Plant height (cm)", type: "number", required: false },
          { name: "watering", label: "Watering details", required: false }, { name: "fertilizer", label: "Fertilizer used", required: false }, { name: "pest_observation", label: "Pest/disease seen", required: false }, { name: "remarks", label: "Remarks", required: false }]}
          onSubmit={async v => { await api("/api/cycle/progress", "POST", { ...v, cycle_id: c.id, week: w.week }); msg("Week saved"); load(); }} />}
        {w.submission && <p className="muted">Submitted {w.submission.submitted_at}</p>}</div>))}</div>
      {c.status === "Active" && c.unlocked_week >= c.total_weeks && <><h3>Harvest</h3><Form submit="Record harvest" fields={[{ name: "quantity_quintals", label: "Quantity (quintals)", type: "number" }, { name: "date", label: "Harvest date", type: "date" }]}
        onSubmit={async v => { await api("/api/cycle/harvest", "POST", { ...v, cycle_id: c.id }); msg("Harvest recorded. See Market and Sell tabs."); load(); }} /></>}</div>))}</>);
}
function Market() {
  const [crop, setCrop] = useState("Rice"); return (<div className="card"><h3>Market analysis</h3><label htmlFor="mc">Crop</label>
    <select id="mc" value={crop} onChange={e => setCrop(e.target.value)}>{["Rice", "Maize", "Cotton", "Chickpea"].map(c => <option key={c}>{c}</option>)}</select><PriceChart crop={crop} /></div>);
}
function Sell() {
  const [agents] = useLoad("/api/agents"); const [mine, load] = useLoad("/api/listings/mine"); const msg = useMsg();
  return (<><div className="card"><h3>List a crop for sale</h3><Form submit="Send for verification" fields={[{ name: "crop", label: "Crop" }, { name: "variety", label: "Variety", required: false }, { name: "quantity_quintals", label: "Quantity (quintals)", type: "number" },
    { name: "expected_price", label: "Expected price ₹/quintal", type: "number" }, { name: "location", label: "Crop location" }, { name: "harvest_date", label: "Harvest date", type: "date", required: false }, { name: "contact", label: "Contact (shown to buyers)" },
    { name: "agent_id", label: "Verification agent", options: (agents || []).map(a => ({ v: a.id, l: a.name })) }]}
    onSubmit={async v => { await api("/api/listings", "POST", v); msg("Sent to agent for verification"); load(); }} /></div>
    <div className="card"><h3>My listings</h3><Table rows={mine} cols={[["crop", "Crop"], ["quantity_quintals", "Qty (q)"], ["expected_price", "Ask ₹"], ["quality", "Quality"], ["status", "Status"]]} /></div></>);
}

/* ---------- agent ---------- */
function AgentSoil() {
  const [bk, load] = useLoad("/api/soil/bookings"); const [sel, setSel] = useState(null); const msg = useMsg();
  return (<><div className="card"><h3>Assigned soil tests</h3><Table rows={bk} cols={[["farmer_name", "Farmer"], ["location", "Location"], ["date", "Date"], ["status", "Status"]]}
    actions={r => r.status !== "Completed" && <button onClick={() => setSel(r)}>Fill soil form</button>} /></div>
    {sel && <div className="card"><h3>Soil test for {sel.farmer_name}</h3><Form fields={SOIL_FIELDS} submit="Submit report" onSubmit={async v => { await api("/api/soil/report", "POST", { ...v, booking_id: sel.id }); msg("Report submitted; farmer notified"); setSel(null); load(); }} /></div>}</>);
}
function AgentVerify() {
  const [rows, load] = useLoad("/api/verify/requests"); const [sel, setSel] = useState(null); const msg = useMsg();
  return (<><div className="card"><h3>Crop verification requests</h3><Table rows={rows} cols={[["owner_name", "Owner"], ["crop", "Crop"], ["quantity_quintals", "Claimed qty"], ["expected_price", "Ask ₹"], ["location", "Location"], ["status", "Status"]]}
    actions={r => r.status === "Verification Pending" && <button onClick={() => setSel(r)}>Verify</button>} /></div>
    {sel && <div className="card"><h3>Verify {sel.crop}</h3><p className="muted">The owner's asking price (₹{sel.expected_price}) is kept; your suggested price is stored separately.</p>
      <Form submit="Submit verification" fields={[{ name: "quality", label: "Quality grade", options: ["Grade A", "Grade B", "Grade C"] }, { name: "measured_quantity", label: "Measured quantity (q)", type: "number" },
        { name: "suggested_price", label: "Suggested price (optional)", type: "number", required: false }, { name: "approve", label: "Decision", options: [{ v: "true", l: "Approve & publish" }, { v: "false", l: "Reject" }] }, { name: "remarks", label: "Remarks", required: false }]}
        onSubmit={async v => { await api("/api/verify/" + sel.id, "POST", { ...v, approve: v.approve === "true" }); msg("Verification saved"); setSel(null); load(); }} /></div>}</>);
}

/* ---------- buyer / company ---------- */
function Browse() {
  const [f, setF] = useState({}); const qs = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();
  const [rows] = useLoad("/api/listings?" + qs, [qs]); const [sel, setSel] = useState(null); const msg = useMsg();
  return (<><div className="card"><h3>Verified crops</h3><div className="row">{["crop", "location", "max_price"].map(k => <div key={k}><label>{k.replace("_", " ")}</label><input value={f[k] || ""} onChange={e => setF({ ...f, [k]: e.target.value })} /></div>)}</div>
    <Table rows={rows} cols={[["crop", "Crop"], ["variety", "Variety"], ["quality", "Quality"], ["quantity_quintals", "Qty (q)"], ["expected_price", "₹/quintal"], ["location", "Location"], ["owner_name", "Seller"], ["contact", "Contact"]]}
      actions={r => <button onClick={() => setSel(r)}>Send quotation</button>} /></div>
    {sel && <div className="card"><h3>Quotation for {sel.crop} (asking ₹{sel.expected_price})</h3><Form submit="Send quotation" fields={[{ name: "quantity_quintals", label: "Quantity (q)", type: "number" }, { name: "offered_price", label: "Offered ₹/quintal", type: "number" },
      { name: "delivery", label: "Delivery", options: ["pickup", "delivery"] }, { name: "message", label: "Message", required: false }]}
      onSubmit={async v => { await api("/api/enquiries", "POST", { ...v, listing_id: sel.id }); msg("Quotation sent"); setSel(null); }} /></div>}</>);
}
function CompanyPosts() {
  const [rows, load] = useLoad("/api/company/posts"); const msg = useMsg();
  return (<><div className="card"><h3>Post a requirement</h3><Form submit="Publish requirement" fields={[{ name: "crop_required", label: "Crop" }, { name: "quantity_quintals", label: "Quantity (q)", type: "number" }, { name: "quality", label: "Quality", required: false },
    { name: "expected_price", label: "Expected ₹/quintal", type: "number" }, { name: "location", label: "Location" }, { name: "last_date", label: "Last date", type: "date", required: false }, { name: "description", label: "Details", required: false }]}
    onSubmit={async v => { await api("/api/company/posts", "POST", v); msg("Published"); load(); }} /></div>
    <div className="card"><h3>My requirements</h3><Table rows={rows} cols={[["crop_required", "Crop"], ["quantity_quintals", "Qty"], ["expected_price", "₹"], ["location", "Location"], ["status", "Status"]]} /></div></>);
}
function CompanyBoard() { const [rows] = useLoad("/api/company/posts"); return <div className="card"><h3>Company requirements</h3><Table rows={rows} cols={[["company_name", "Company"], ["crop_required", "Crop"], ["quantity_quintals", "Qty (q)"], ["quality", "Quality"], ["expected_price", "₹/q"], ["location", "Location"], ["last_date", "Last date"]]} /></div>; }

/* ---------- admin ---------- */
function AdminUsers() {
  const [rows, load] = useLoad("/api/admin/users"); const [st] = useLoad("/api/admin/stats");
  const call = p => api(p, "POST").then(load);
  return (<><div className="card"><h3>System statistics</h3><div className="grid">{st && Object.entries(st).map(([k, v]) => <div key={k}><b>{v}</b><div className="muted">{k.replace("_", " ")}</div></div>)}</div></div>
    <div className="card"><h3>Users</h3><Table rows={rows?.map(u => ({ ...u, status: u.suspended ? "Rejected" : u.approved ? "Completed" : "Pending" }))} cols={[["name", "Name"], ["email", "Email"], ["role", "Role"], ["status", "Status"]]}
      actions={u => u.role !== "admin" && <div className="row">{!u.approved && <button onClick={() => call(`/api/admin/users/${u.id}/approve`)}>Approve</button>}
        <button className="warn" onClick={() => call(`/api/admin/users/${u.id}/suspend?suspended=${!u.suspended}`)}>{u.suspended ? "Unsuspend" : "Suspend"}</button></div>} /></div></>);
}
function AdminMarket() {
  const msg = useMsg(); return (<div className="card"><h3>Add market price</h3><Form submit="Add price" fields={[{ name: "crop", label: "Crop" }, { name: "market", label: "Market" }, { name: "location", label: "Location" }, { name: "price", label: "₹ per quintal", type: "number" }, { name: "date", label: "Date", type: "date" }]}
    onSubmit={async v => { await api("/api/market/prices", "POST", v); msg("Price added"); }} /></div>);
}

/* ---------- shell ---------- */
export default function App() {
  const [user, setUser] = useState(null); const [ready, setReady] = useState(false); const [tab, setTab] = useState(0); const [m, setM] = useState(null);
  const flash = useCallback((text, err) => { setM({ text, err }); setTimeout(() => setM(null), 4000); }, []);
  useEffect(() => { if (session.token) api("/api/auth/me").then(setUser).catch(() => session.set(null)).finally(() => setReady(true)); else setReady(true); }, []);
  const tabsFor = (r) => ({
    farmer: [["Soil test", <FarmerSoil />], ["Recommendation", <FarmerRecommend goFarming={() => setTab(2)} />], ["My farming", <FarmerFarming />], ["Market", <Market />], ["Sell crops", <Sell />], ["Enquiries", <Enquiries />], ["Orders", <Orders />], ["Company needs", <CompanyBoard />]],
    seller: [["Sell crops", <Sell />], ["Enquiries", <Enquiries />], ["Orders", <Orders />], ["Market", <Market />], ["Company needs", <CompanyBoard />]],
    buyer: [["Browse crops", <Browse />], ["My enquiries", <Enquiries />], ["Orders", <Orders />], ["Market", <Market />]],
    agent: [["Soil tests", <AgentSoil />], ["Crop verification", <AgentVerify />]],
    company: [["Requirements", <CompanyPosts />], ["Available crops", <Browse />], ["My enquiries", <Enquiries />], ["Orders", <Orders />]],
    admin: [["Users & stats", <AdminUsers />], ["Market data", <AdminMarket />], ["Market", <Market />]],
  }[r]).concat([["Notifications", <Notifications />]]);
  if (!ready) return <div className="loading-screen"><div className="brand-mark">SA</div><p>Loading Smart Agriculture…</p></div>;
  return (<MsgCtx.Provider value={flash}>
    <header><div className="header-brand"><div className="brand-mark small" aria-hidden="true">SA</div><h1>Smart Agriculture</h1></div>{user && <div className="profile-wrap"><div className="profile-copy"><strong>{user.name}</strong><span>{user.role}{user.role === "agent" && !user.approved ? " · awaiting approval" : ""}</span></div><button className="signout" onClick={() => { session.set(null); setUser(null); setTab(0); }}>Sign out</button></div>}</header>
    {m && <main style={{ paddingBottom: 0 }}><div className={"msg" + (m.err ? " err" : "")} role="status">{m.text}</div></main>}
    {!user ? <Auth onAuth={u => { setUser(u); setTab(0); }} /> : (() => { const tabs = tabsFor(user.role);
      return (<div className="app-shell"><nav aria-label="Sections">{tabs.map((t, i) => <button key={t[0]} className={i === tab ? "on" : ""} onClick={() => setTab(i)}><span className="nav-dot" aria-hidden="true" />{t[0]}</button>)}</nav><main key={tab} className="workspace"><div className="page-heading"><div><p className="eyebrow">{user.role} workspace</p><h2>{tabs[tab]?.[0]}</h2></div></div>{tabs[tab]?.[1]}</main></div>); })()}
  </MsgCtx.Provider>);
}
