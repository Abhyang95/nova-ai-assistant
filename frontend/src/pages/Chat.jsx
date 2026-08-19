import { useState } from "react";
import API from "../services/api";

function Chat() {
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!message.trim() || loading) {
      return;
    }

    try {
      setLoading(true);

      const result = await API.post("/chat/", {
        message: message.trim(),
        conversation_id: "conversation-001",
      });

      setResponse(result.data.answer);
      setMessage("");

    } catch (error) {
      console.error("Chat error:", error);

      setResponse(
        "Something went wrong while contacting the AI."
      );

    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <main className="min-h-screen bg-slate-950 text-white p-8">

      <div className="max-w-4xl mx-auto">

        <h1 className="text-3xl font-bold mb-8">
          🤖 Nova AI Assistant
        </h1>

        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6">

          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask Nova anything..."
            rows={5}
            className="
              w-full
              bg-slate-800
              border
              border-slate-700
              rounded-xl
              p-4
              text-white
              outline-none
              resize-none
              focus:border-indigo-500
            "
          />

          <div className="flex justify-end mt-4">

            <button
              onClick={sendMessage}
              disabled={loading || !message.trim()}
              className="
                bg-indigo-600
                hover:bg-indigo-500
                px-6
                py-3
                rounded-xl
                font-semibold
                transition
                disabled:opacity-50
                disabled:cursor-not-allowed
              "
            >
              {loading ? "Thinking..." : "Send Message"}
            </button>

          </div>

          {response && (
            <div className="
              mt-8
              bg-slate-800
              border
              border-slate-700
              rounded-xl
              p-6
            ">

              <h2 className="
                text-lg
                font-semibold
                text-indigo-400
                mb-4
              ">
                Nova
              </h2>

              <div className="
                whitespace-pre-wrap
                break-words
                text-slate-200
                leading-7
              ">
                {response}
              </div>

            </div>
          )}

        </div>

      </div>

    </main>
  );
}

export default Chat;