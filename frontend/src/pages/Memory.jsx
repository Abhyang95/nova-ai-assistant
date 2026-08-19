import { Database, Brain } from "lucide-react";

function Memory() {
  return (
    <div className="min-h-screen bg-slate-950 text-white p-8">
      
      <div className="max-w-5xl mx-auto">

        {/* Header */}
        <div className="flex items-center gap-4 mb-8">

          <div
            className="
              w-12
              h-12
              rounded-2xl
              bg-indigo-600/20
              border
              border-indigo-500/30
              flex
              items-center
              justify-center
            "
          >
            <Brain
              size={24}
              className="text-indigo-400"
            />
          </div>

          <div>
            <h1 className="text-3xl font-bold">
              Memory
            </h1>

            <p className="text-slate-400 mt-1">
              Manage what Nova remembers about you.
            </p>
          </div>

        </div>


        {/* Memory Status */}
        <div
          className="
            bg-slate-900
            border
            border-slate-800
            rounded-2xl
            p-6
            mb-6
          "
        >

          <div className="flex items-center justify-between">

            <div className="flex items-center gap-4">

              <div
                className="
                  w-10
                  h-10
                  rounded-xl
                  bg-emerald-500/10
                  flex
                  items-center
                  justify-center
                "
              >
                <Database
                  size={20}
                  className="text-emerald-400"
                />
              </div>

              <div>

                <h2 className="font-semibold">
                  Long-term Memory
                </h2>

                <p className="text-sm text-slate-500">
                  Nova's persistent memory
                </p>

              </div>

            </div>


            <div className="flex items-center gap-2">

              <span className="w-2 h-2 rounded-full bg-emerald-400" />

              <span className="text-sm text-emerald-400">
                Active
              </span>

            </div>

          </div>

        </div>


        {/* Empty State */}
        <div
          className="
            bg-slate-900
            border
            border-slate-800
            rounded-2xl
            p-10
            text-center
          "
        >

          <div
            className="
              mx-auto
              w-14
              h-14
              rounded-2xl
              bg-slate-800
              flex
              items-center
              justify-center
              mb-4
            "
          >
            <Brain
              size={25}
              className="text-slate-500"
            />
          </div>

          <h2 className="text-lg font-semibold">
            No memories yet
          </h2>

          <p className="text-slate-500 mt-2">
            Memories created by Nova will appear here.
          </p>

        </div>

      </div>

    </div>
  );
}

export default Memory;