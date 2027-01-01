import {useEffect, useState} from "react";
import {api} from "../lib/api";
export default function Impact(){
  const [data,setData]=useState();
  useEffect(()=>{api.getImpact().then(setData).catch(()=>setData(null))},[]);
  return <section className="max-w-6xl m-auto py-16 px-6">
    <h2 className="text-3xl font-bold mb-6">Verified pickups</h2>
    {data?<div className="grid sm:grid-cols-4 gap-4">
      {[[data.total_donations_completed,"Pickups"],[data.total_kg_saved,"Kilograms"],[data.active_donors,"Donor accounts"],[data.active_recipients,"Recipient accounts"]].map(([n,l])=>
      <div key={l} className="rounded-2xl p-6 bg-emerald-50"><strong className="block text-3xl text-emerald-800">{n}</strong>{l}</div>)}
    </div>:<p>{data===null?"Live statistics unavailable.":"Checking pickup records…"}</p>}
    <a href="/impact" className="block mt-4 text-emerald-800 underline">View dashboard</a>
  </section>
}
