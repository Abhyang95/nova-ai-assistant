import {
  Sparkles,
} from "lucide-react";


function Navbar() {

  return (
    <header
      className="
        h-16
        shrink-0
        border-b
        border-zinc-800/80
        bg-black/90
        backdrop-blur-xl
      "
    >

      <div
        className="
          h-full
          px-6
          flex
          items-center
          justify-between
        "
      >

        {/* ==================================================
            LEFT — NOVA BRAND
        ================================================== */}

        <div
          className="
            flex
            items-center
            gap-3
          "
        >

          {/* Nova Icon */}

          <div
            className="
              w-9
              h-9
              rounded-xl
              bg-zinc-900
              border
              border-zinc-700
              flex
              items-center
              justify-center
              shadow-lg
              shadow-black/20
            "
          >

            <Sparkles
              size={18}
              className="text-zinc-200"
            />

          </div>


          {/* Brand Text */}

          <div>

            <h1
              className="
                text-sm
                font-semibold
                text-zinc-100
              "
            >
              Nova AI
            </h1>

            <p
              className="
                text-xs
                text-zinc-500
              "
            >
              Personal Assistant
            </p>

          </div>

        </div>


        {/* ==================================================
            RIGHT SIDE
            Intentionally empty.
            
            Search, notifications and account controls
            have been removed because they are not functional.
        ================================================== */}

        <div />

      </div>

    </header>
  );
}


export default Navbar;