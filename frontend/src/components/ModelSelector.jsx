function ModelSelector() {
  return (
    <select className="bg-slate-800 rounded-xl px-4 py-2 outline-none border border-slate-700">
      <option>Gemini 3.6 Flash</option>
      <option>Gemini 3.5 Flash</option>
      <option>Gemini 2.5 Pro</option>
    </select>
  );
}

export default ModelSelector;