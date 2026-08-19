import {
  Plus,
  MessageSquare,
  Clock3,
  Database,
  Sparkles,
  ChevronRight,
} from "lucide-react";

import {
  NavLink,
  useNavigate,
} from "react-router-dom";


function Sidebar({
  onNewChat,
}) {

  const navigate = useNavigate();


  // ==========================================================
  // NAVIGATION
  //
  // Only functional sections are kept.
  //
  // Removed:
  // - Settings
  // ==========================================================

  const navItems = [

    {
      name: "Chats",
      icon: MessageSquare,
      path: "/chat",
    },

    {
      name: "History",
      icon: Clock3,
      path: "/history",
    },

    {
      name: "Memory",
      icon: Database,
      path: "/memory",
    },

  ];


  return (

    <aside
      className="
        w-72
        min-h-screen
        flex
        flex-col

        bg-black

        border-r
        border-zinc-800/80

        text-zinc-100
      "
    >

      {/* =====================================================
          BRAND
      ===================================================== */}

      <div
        className="
          px-6
          pt-6
          pb-5
        "
      >

        <div
          className="
            flex
            items-center
            gap-3
          "
        >

          {/* Nova Logo */}

          <div
            className="
              w-10
              h-10
              rounded-xl

              bg-zinc-900

              border
              border-zinc-700

              flex
              items-center
              justify-center

              shadow-lg
              shadow-black/30
            "
          >

            <Sparkles
              size={21}
              className="text-zinc-200"
            />

          </div>


          {/* Nova Brand */}

          <div>

            <h1
              className="
                font-bold
                text-lg
                tracking-tight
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

      </div>


      {/* =====================================================
          NEW CHAT
      ===================================================== */}

      <div
        className="
          px-4
        "
      >

        <button
          onClick={() => {

            if (onNewChat) {

              onNewChat();

            } else {

              navigate("/chat");

            }

          }}
          className="
            group

            w-full

            flex
            items-center
            justify-between

            bg-zinc-100
            hover:bg-white

            text-black

            active:scale-[0.98]

            rounded-xl

            py-3
            px-4

            transition-all
            duration-200

            shadow-lg
            shadow-black/20
          "
        >

          {/* Button Content */}

          <div
            className="
              flex
              items-center
              gap-3
            "
          >

            <div
              className="
                w-7
                h-7

                rounded-lg

                bg-black/10

                flex
                items-center
                justify-center
              "
            >

              <Plus
                size={18}
                className="text-black"
              />

            </div>


            <span
              className="
                font-semibold
                text-sm
              "
            >
              New Chat
            </span>

          </div>


          {/* Arrow */}

          <ChevronRight
            size={17}
            className="
              opacity-0

              group-hover:opacity-100

              -translate-x-1
              group-hover:translate-x-0

              transition-all

              text-zinc-600
            "
          />

        </button>

      </div>


      {/* =====================================================
          WORKSPACE NAVIGATION
      ===================================================== */}

      <div
        className="
          px-4
          mt-8
        "
      >

        <p
          className="
            px-3
            mb-3

            text-[11px]
            font-semibold
            uppercase

            tracking-widest

            text-zinc-600
          "
        >
          Workspace
        </p>


        <nav
          className="
            space-y-1.5
          "
        >

          {navItems.map((item) => {

            const Icon = item.icon;


            return (

              <NavLink
                key={item.name}
                to={item.path}

                className={({ isActive }) =>

                  `
                    group

                    flex
                    items-center
                    justify-between

                    w-full

                    rounded-xl

                    px-3
                    py-3

                    text-sm

                    transition-all
                    duration-200

                    ${
                      isActive
                        ? `
                          bg-zinc-900
                          text-zinc-100
                          border
                          border-zinc-800
                        `
                        : `
                          text-zinc-500
                          hover:text-zinc-200
                          hover:bg-zinc-900/60
                        `
                    }
                  `
                }
              >

                {({ isActive }) => (

                  <>

                    {/* Navigation Item */}

                    <div
                      className="
                        flex
                        items-center
                        gap-3
                      "
                    >

                      <div
                        className={`
                          w-8
                          h-8

                          rounded-lg

                          flex
                          items-center
                          justify-center

                          transition

                          ${
                            isActive
                              ? `
                                bg-zinc-800
                                text-zinc-100
                              `
                              : `
                                text-zinc-600
                                group-hover:text-zinc-300
                              `
                          }
                        `}
                      >

                        <Icon
                          size={18}
                        />

                      </div>


                      <span
                        className="
                          font-medium
                        "
                      >
                        {item.name}
                      </span>

                    </div>


                    {/* Active Indicator */}

                    {isActive && (

                      <div
                        className="
                          w-1.5
                          h-1.5

                          rounded-full

                          bg-zinc-300
                        "
                      />

                    )}

                  </>

                )}

              </NavLink>

            );

          })}

        </nav>

      </div>


      {/* =====================================================
          MEMORY STATUS
      ===================================================== */}

      <div
        className="
          px-4
          mt-6
        "
      >

        <div
          className="
            rounded-xl

            border
            border-zinc-800

            bg-zinc-950

            p-4
          "
        >

          {/* Memory Header */}

          <div
            className="
              flex
              items-center
              gap-3
              mb-3
            "
          >

            <div
              className="
                w-8
                h-8

                rounded-lg

                bg-zinc-900

                border
                border-zinc-800

                text-zinc-300

                flex
                items-center
                justify-center
              "
            >

              <Database
                size={17}
              />

            </div>


            <div>

              <p
                className="
                  text-sm
                  font-medium
                  text-zinc-200
                "
              >
                Memory
              </p>

              <p
                className="
                  text-xs
                  text-zinc-600
                "
              >
                Assistant memory
              </p>

            </div>

          </div>


          {/* Memory Status */}

          <div
            className="
              flex
              items-center
              gap-2
            "
          >

            <div
              className="
                w-2
                h-2
                rounded-full
                bg-zinc-300
              "
            />

            <span
              className="
                text-xs
                text-zinc-500
              "
            >
              Memory active
            </span>

          </div>

        </div>

      </div>


      {/* =====================================================
          FLEXIBLE SPACE
      ===================================================== */}

      <div
        className="
          flex-1
        "
      />


      {/* =====================================================
          FOOTER
          
          Account controls removed.
          Settings removed.
          Only simple branding remains.
      ===================================================== */}

      <div
        className="
          border-t
          border-zinc-800/80

          px-4
          py-5
        "
      >

        <p
          className="
            text-[10px]
            text-zinc-700

            text-center
          "
        >
          Nova AI • Personal Assistant
        </p>

      </div>

    </aside>

  );
}


export default Sidebar;