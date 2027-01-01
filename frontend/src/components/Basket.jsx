import { useState } from "react";
import { api } from "../lib/api";

export default function Basket() {
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function calculate(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const value = key => Number(form.get(key));
    setBusy(true); setError(""); setResult(null);
    try {
      setResult(await api.basket({day: form.get("day"), sold:[0,1,2].map(value),
        stock:value("stock"), minimum:value("minimum")}));
    } catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }
  return <details className="rounded-3xl bg-emerald-950 text-white p-6 mb-6">
    <summary className="cursor-pointer font-semibold text-lg">Bakery planner · 4 pm forecast</summary>
    <p className="text-sm text-emerald-100 mt-3">Research demo trained on one French bakery. Start with the example or enter sales before 4 pm. Only combine breads the recipient accepts interchangeably.</p>
    <form onSubmit={calculate} onChange={()=>{setResult(null);setError("")}}>
      <fieldset disabled={busy} className="grid sm:grid-cols-3 gap-4 my-5">
        {[["day","Sales date","2022-06-01"],["stock","Loaves left at 4 pm",100],["minimum","Minimum pickup",10],
          [0,"Traditional baguettes sold",120],[1,"Baguettes sold",20],[2,"Banettes sold",16]].map(([key,label,start])=>
          <label key={key} className="text-sm">{label}
            <input name={key} required className="block mt-1 w-full rounded-xl bg-white text-emerald-950 p-3"
              defaultValue={start} type={key==="day"?"date":"number"} min={key==="day"?undefined:key==="minimum"?1:0} max={key==="day"?undefined:10000}/>
          </label>)}
      </fieldset>
      <button disabled={busy} className="bg-lime-300 text-emerald-950 rounded-full px-5 py-2 font-bold">{busy?"Calculating…":"Estimate basket"}</button>
    </form>
    <p role="alert">{error}</p>
    {result && <div aria-live="polite" className="mt-5">
      <div className="grid sm:grid-cols-3 gap-3">
      {[[result.reserve,"Sales reserve"],[result.early,"Provisional offer"],[result.standby,"Extra if available"]].map(([n,label])=>
        <div key={label} className="p-4 bg-white/10 rounded-2xl"><strong className="block text-3xl text-lime-200">{n}</strong>{label}</div>)}
      </div>
      <p className="mt-4">Expected evening sales of {result.estimate} loaves. {result.meets_minimum?"Pickup minimum reached.":"Hold until recount."}</p>
      {result.outside_training_range && <p className="text-amber-200">Sales exceed training range. Use manual review.</p>}
      <p className="text-sm mt-2 text-emerald-100">Recount at closing. Confirm product restrictions and weigh eligible stock in kg before posting. This forecast does not assess food safety or notify recipients.</p>
    </div>}
  </details>;
}
