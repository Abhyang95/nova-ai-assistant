import {
  Sparkles,
  User,
  Search,
  CloudSun,
  Calculator,
  Code2,
  Globe,
  Wrench,
  Loader2,
  CheckCircle2,
  XCircle,
} from "lucide-react";


// ============================================================
// CHAT WINDOW
// ============================================================

function ChatWindow({
  messages = [],
  loading = false,
}) {
  return (
    <main className="flex-1 overflow-y-auto">

      <div className="max-w-4xl mx-auto px-6 py-10">

        {/* ==================================================
            WELCOME
        ================================================== */}

        {messages.length === 0 && !loading && (
          <div className="text-center py-20">

            <div
              className="
                mx-auto
                w-16
                h-16
                rounded-2xl
                bg-indigo-600/20
                border
                border-indigo-500/30
                flex
                items-center
                justify-center
                mb-5
              "
            >
              <Sparkles
                size={28}
                className="text-indigo-400"
              />
            </div>

            <h1 className="text-3xl font-bold text-white">
              How can I help you today?
            </h1>

            <p className="text-slate-400 mt-3">
              Ask Nova anything.
            </p>

          </div>
        )}


        {/* ==================================================
            MESSAGES
        ================================================== */}

        <div className="space-y-6">

          {messages.map(
            (message, index) => (
              <Message
                key={message.id || index}
                role={message.role}
                content={message.content}
                toolEvents={
                  Array.isArray(message.tool_events)
                    ? message.tool_events
                    : []
                }
              />
            )
          )}


          {/* =================================================
              LOADING
          ================================================= */}

          {loading && (
            <div className="flex items-start gap-4">

              <div
                className="
                  shrink-0
                  w-9
                  h-9
                  rounded-xl
                  bg-indigo-600/20
                  border
                  border-indigo-500/30
                  flex
                  items-center
                  justify-center
                "
              >
                <Sparkles
                  size={17}
                  className="text-indigo-400"
                />
              </div>

              <div
                className="
                  bg-slate-900
                  border
                  border-slate-800
                  rounded-2xl
                  px-5
                  py-4
                "
              >
                <div className="flex gap-1">

                  <span
                    className="
                      w-2
                      h-2
                      rounded-full
                      bg-slate-500
                      animate-bounce
                    "
                  />

                  <span
                    className="
                      w-2
                      h-2
                      rounded-full
                      bg-slate-500
                      animate-bounce
                      [animation-delay:150ms]
                    "
                  />

                  <span
                    className="
                      w-2
                      h-2
                      rounded-full
                      bg-slate-500
                      animate-bounce
                      [animation-delay:300ms]
                    "
                  />

                </div>
              </div>

            </div>
          )}

        </div>

      </div>

    </main>
  );
}


// ============================================================
// MESSAGE
// ============================================================

function Message({
  role,
  content,
  toolEvents = [],
}) {
  const isUser = role === "user";

  return (
    <div
      className={`
        flex
        items-start
        gap-4
        ${isUser ? "justify-end" : ""}
      `}
    >

      {/* ====================================================
          AI ICON
      ==================================================== */}

      {!isUser && (
        <div
          className="
            shrink-0
            w-9
            h-9
            rounded-xl
            bg-indigo-600/20
            border
            border-indigo-500/30
            flex
            items-center
            justify-center
          "
        >
          <Sparkles
            size={17}
            className="text-indigo-400"
          />
        </div>
      )}


      {/* ====================================================
          CONTENT
      ==================================================== */}

      <div
        className={`
          max-w-[75%]
          min-w-0
          ${isUser ? "" : "space-y-3"}
        `}
      >

        {!isUser && toolEvents.length > 0 && (
          <ToolEvents events={toolEvents} />
        )}


        <div
          className={`
            rounded-2xl
            px-5
            py-4
            whitespace-pre-wrap
            wrap-break-word
            overflow-hidden
            leading-7

            ${
              isUser
                ? "bg-indigo-600 text-white"
                : "bg-slate-900 border border-slate-800 text-slate-200"
            }
          `}
        >
          {content}
        </div>

      </div>


      {/* ====================================================
          USER ICON
      ==================================================== */}

      {isUser && (
        <div
          className="
            shrink-0
            w-9
            h-9
            rounded-xl
            bg-slate-800
            border
            border-slate-700
            flex
            items-center
            justify-center
          "
        >
          <User
            size={17}
            className="text-slate-300"
          />
        </div>
      )}

    </div>
  );
}


// ============================================================
// TOOL EVENTS
// ============================================================

function ToolEvents({
  events = [],
}) {
  if (!events.length) {
    return null;
  }

  return (
    <div
      className="
        rounded-xl
        border
        border-slate-800
        bg-slate-950/70
        overflow-hidden
      "
    >

      {/* ==================================================
          HEADER
      ================================================== */}

      <div
        className="
          flex
          items-center
          gap-2
          px-4
          py-2.5
          border-b
          border-slate-800
          text-xs
          text-slate-400
        "
      >
        <Wrench size={13} />

        <span>
          Nova used {events.length}{" "}
          tool{events.length !== 1 ? "s" : ""}
        </span>
      </div>


      {/* ==================================================
          EVENTS
      ================================================== */}

      <div className="p-3 space-y-2">

        {events.map(
          (event, index) => (
            <ToolEvent
              key={`${event.tool || "tool"}-${index}`}
              event={event}
            />
          )
        )}

      </div>

    </div>
  );
}


// ============================================================
// SINGLE TOOL EVENT
// ============================================================

function ToolEvent({
  event = {},
}) {

  const tool =
    event.tool ||
    event.name ||
    "unknown";


  const status =
    event.status ||
    "completed";


  const normalized =
    String(tool).toLowerCase();


  // ==========================================================
  // TOOL ICON + LABEL
  // ==========================================================

  let ToolIcon = Wrench;

  let label = "Tool";


  if (
    normalized.includes("search") ||
    normalized.includes("web")
  ) {

    ToolIcon = Search;
    label = "Web Search";

  } else if (
    normalized.includes("weather")
  ) {

    ToolIcon = CloudSun;
    label = "Weather";

  } else if (
    normalized.includes("calculator") ||
    normalized.includes("calculate")
  ) {

    ToolIcon = Calculator;
    label = "Calculator";

  } else if (
    normalized.includes("python") ||
    normalized.includes("analysis")
  ) {

    ToolIcon = Code2;
    label = "Python Analysis";

  } else if (
    normalized.includes("api")
  ) {

    ToolIcon = Globe;
    label = "API Request";
  }


  // ==========================================================
  // TOOL INPUT
  // ==========================================================

  const input =
    event.arguments ||
    event.input ||
    null;


  // ==========================================================
  // STATUS
  // ==========================================================

  const normalizedStatus =
    String(status).toLowerCase();


  let statusLabel = "COMPLETED";


  if (
    normalizedStatus === "running"
  ) {

    statusLabel = "RUNNING";

  } else if (
    normalizedStatus === "error"
  ) {

    statusLabel = "ERROR";
  }


  // ==========================================================
  // STATUS ICON
  // ==========================================================

  let StatusIcon = CheckCircle2;

  let statusIconClass =
    "text-emerald-400";


  if (
    normalizedStatus === "running"
  ) {

    StatusIcon = Loader2;
    statusIconClass =
      "text-indigo-400 animate-spin";

  } else if (
    normalizedStatus === "error"
  ) {

    StatusIcon = XCircle;
    statusIconClass =
      "text-red-400";
  }


  return (
    <div
      className="
        flex
        items-center
        gap-3
        px-3
        py-2
        rounded-lg
        bg-slate-900
        border
        border-slate-800
      "
    >

      {/* ====================================================
          TOOL ICON
      ==================================================== */}

      <div
        className="
          w-7
          h-7
          rounded-lg
          bg-slate-800
          flex
          items-center
          justify-center
          shrink-0
        "
      >

        <ToolIcon
          size={14}
          className="text-slate-300"
        />

      </div>


      {/* ====================================================
          TOOL NAME + INPUT
      ==================================================== */}

      <div
        className="
          flex-1
          min-w-0
        "
      >

        <p
          className="
            text-xs
            font-medium
            text-slate-300
          "
        >
          {label}
        </p>


        {input && (
          <p
            className="
              text-[11px]
              text-slate-500
              truncate
            "
            title={formatToolInput(tool, input)}
          >
            {formatToolInput(tool, input)}
          </p>
        )}

      </div>


      {/* ====================================================
          STATUS
      ==================================================== */}

      <div
        className="
          flex
          items-center
          gap-1.5
          shrink-0
        "
      >

        <StatusIcon
          size={12}
          className={statusIconClass}
        />

        <span
          className={`
            text-[10px]
            tracking-wide
            font-medium

            ${
              normalizedStatus === "error"
                ? "text-red-400"
                : normalizedStatus === "running"
                ? "text-amber-400"
                : "text-emerald-400"
            }
          `}
        >
          {statusLabel}
        </span>

      </div>

    </div>
  );
}


// ============================================================
// PROFESSIONAL TOOL INPUT FORMATTER
// ============================================================

function formatToolInput(
  tool,
  value
) {

  if (
    value === null ||
    value === undefined
  ) {
    return "";
  }


  if (
    typeof value === "string"
  ) {
    return value;
  }


  if (
    typeof value !== "object"
  ) {
    return String(value);
  }


  const normalized =
    String(tool || "").toLowerCase();


  // ==========================================================
  // WEATHER
  // ==========================================================

  if (
    normalized.includes("weather")
  ) {

    const location =
      value.location;

    if (location) {
      return String(location);
    }

    return "";
  }


  // ==========================================================
  // WEB SEARCH
  // ==========================================================

  if (
    normalized.includes("search") ||
    normalized.includes("web")
  ) {

    const query =
      value.query;

    if (query) {
      return String(query);
    }

    return "";
  }


  // ==========================================================
  // CALCULATOR
  // ==========================================================

  if (
    normalized.includes("calculate") ||
    normalized.includes("calculator")
  ) {

    const expression =
      value.expression;

    if (expression) {
      return String(expression);
    }

    return "";
  }


  // ==========================================================
  // PYTHON ANALYSIS
  // ==========================================================

  if (
    normalized.includes("python") ||
    normalized.includes("analysis")
  ) {

    const expression =
      value.expression;

    if (expression) {
      return String(expression);
    }

    return "";
  }


  // ==========================================================
  // API REQUEST
  // ==========================================================

  if (
    normalized.includes("api")
  ) {

    const method =
      value.method;

    const url =
      value.url;

    if (method && url) {

      return (
        `${String(method).toUpperCase()}`
        + " • "
        + shortenUrl(url)
      );
    }

    if (url) {
      return shortenUrl(url);
    }

    return "";
  }


  // ==========================================================
  // GENERIC OBJECT
  // ==========================================================

  const entries =
    Object.entries(value);


  if (!entries.length) {
    return "";
  }


  return entries
    .slice(0, 3)
    .map(
      ([key, val]) => {

        if (
          val === null ||
          val === undefined
        ) {
          return null;
        }

        if (
          typeof val === "object"
        ) {
          return null;
        }

        return (
          `${humanizeKey(key)}: ${String(val)}`
        );
      }
    )
    .filter(Boolean)
    .join(" • ");
}


// ============================================================
// HUMANIZE KEY
// ============================================================

function humanizeKey(
  key
) {

  return String(key)
    .replace(
      /_/g,
      " "
    )
    .replace(
      /\b\w/g,
      char => char.toUpperCase()
    );
}


// ============================================================
// SHORTEN URL
// ============================================================

function shortenUrl(
  url
) {

  const text =
    String(url);


  if (
    text.length <= 70
  ) {
    return text;
  }


  return (
    text.slice(0, 67)
    + "..."
  );
}


// ============================================================
// EXPORT
// ============================================================

export default ChatWindow;