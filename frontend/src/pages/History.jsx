import { useEffect, useState } from "react";

import {
  MessageSquare,
  Clock3,
  Trash2,
  ArrowRight,
} from "lucide-react";

import { useNavigate } from "react-router-dom";


// ============================================================
// PRODUCTION API URL
// ============================================================

const API_URL = (
  import.meta.env.VITE_API_URL ||
  "https://nova-ai-assistant-hy8a.onrender.com"
).replace(/\/$/, "");


function History() {

  const [conversations, setConversations] =
    useState([]);

  const [loading, setLoading] =
    useState(true);

  const [deletingId, setDeletingId] =
    useState(null);

  const navigate =
    useNavigate();


  // ==========================================================
  // LOAD HISTORY
  // ==========================================================

  useEffect(() => {

    let cancelled = false;


    const fetchHistory = async () => {

      try {

        setLoading(true);

        console.log(
          "Loading history from:",
          `${API_URL}/history/`
        );


        const response =
          await fetch(
            `${API_URL}/history/`
          );


        if (!response.ok) {

          const errorText =
            await response.text();

          console.error(
            "History API error:",
            response.status,
            errorText
          );

          throw new Error(
            `HTTP ${response.status}`
          );

        }


        const data =
          await response.json();


        console.log(
          "History response:",
          data
        );


        if (!cancelled) {

          setConversations(
            Array.isArray(data)
              ? data
              : []
          );

        }


      } catch (error) {

        console.error(
          "History error:",
          error
        );


        if (!cancelled) {

          setConversations([]);

        }


      } finally {

        if (!cancelled) {

          setLoading(false);

        }

      }

    };


    fetchHistory();


    return () => {

      cancelled = true;

    };

  }, []);


  // ==========================================================
  // OPEN CONVERSATION
  // ==========================================================

  const openConversation =
    (conversationId) => {

      if (!conversationId) {
        return;
      }

      navigate(
        `/chat/${conversationId}`
      );

    };


  // ==========================================================
  // DELETE CONVERSATION
  // ==========================================================

  const deleteConversation =
    async (
      conversationId
    ) => {

      if (!conversationId) {
        return;
      }


      const confirmed =
        window.confirm(
          "Delete this conversation? This cannot be undone."
        );


      if (!confirmed) {

        return;

      }


      try {

        setDeletingId(
          conversationId
        );


        console.log(
          "Deleting conversation:",
          conversationId
        );


        const response =
          await fetch(
            `${API_URL}/history/${conversationId}`,
            {
              method: "DELETE",
            }
          );


        if (!response.ok) {

          const errorText =
            await response.text();

          console.error(
            "Delete API error:",
            response.status,
            errorText
          );

          throw new Error(
            `HTTP ${response.status}`
          );

        }


        // ====================================================
        // REMOVE DELETED CONVERSATION FROM UI
        // ====================================================

        setConversations(
          (previous) =>
            previous.filter(
              (conversation) =>
                conversation.conversation_id !==
                conversationId
            )
        );


      } catch (error) {

        console.error(
          "Delete conversation error:",
          error
        );


        alert(
          "Failed to delete conversation."
        );


      } finally {

        setDeletingId(
          null
        );

      }

    };


  // ==========================================================
  // RENDER
  // ==========================================================

  return (

    <div
      className="
        min-h-screen
        bg-slate-950
        text-white
        p-8
      "
    >

      <div
        className="
          max-w-5xl
          mx-auto
        "
      >

        {/* ==================================================
            HEADER
        ================================================== */}

        <div className="mb-8">

          <h1
            className="
              text-3xl
              font-bold
            "
          >
            Conversation History
          </h1>


          <p
            className="
              text-slate-400
              mt-2
            "
          >
            Your previous conversations with Nova.
          </p>

        </div>


        {/* ==================================================
            LOADING
        ================================================== */}

        {loading && (

          <div
            className="
              text-slate-400
              py-10
              text-center
            "
          >
            Loading conversations...
          </div>

        )}


        {/* ==================================================
            EMPTY
        ================================================== */}

        {!loading &&
          conversations.length === 0 && (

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

              <MessageSquare
                size={35}
                className="
                  mx-auto
                  text-slate-600
                  mb-4
                "
              />


              <h2
                className="
                  text-lg
                  font-semibold
                "
              >
                No conversations yet
              </h2>


              <p
                className="
                  text-slate-500
                  mt-2
                "
              >
                Start a conversation with Nova.
              </p>

            </div>

          )}


        {/* ==================================================
            CONVERSATIONS
        ================================================== */}

        {!loading &&
          conversations.length > 0 && (

            <div className="space-y-3">

              {conversations.map(
                (conversation) => (

                  <div
                    key={
                      conversation.conversation_id
                    }
                    className="
                      w-full
                      bg-slate-900
                      border
                      border-slate-800
                      hover:border-indigo-500/40
                      rounded-2xl
                      p-5
                      transition-all
                      group
                    "
                  >

                    <div
                      className="
                        flex
                        items-center
                        justify-between
                        gap-4
                      "
                    >

                      {/* ==================================
                          CONVERSATION
                      ================================== */}

                      <button
                        type="button"
                        onClick={() =>
                          openConversation(
                            conversation.conversation_id
                          )
                        }
                        className="
                          flex
                          items-center
                          gap-4
                          min-w-0
                          flex-1
                          text-left
                        "
                      >

                        <div
                          className="
                            shrink-0
                            w-11
                            h-11
                            rounded-xl
                            bg-indigo-500/10
                            border
                            border-indigo-500/20
                            flex
                            items-center
                            justify-center
                          "
                        >

                          <MessageSquare
                            size={19}
                            className="text-indigo-400"
                          />

                        </div>


                        <div className="min-w-0">

                          <h3
                            className="
                              font-semibold
                              truncate
                              text-white
                            "
                          >
                            {conversation.title ||
                              "New Chat"}
                          </h3>


                          <div
                            className="
                              flex
                              items-center
                              gap-3
                              mt-1
                              text-xs
                              text-slate-500
                            "
                          >

                            <span>
                              {conversation.message_count ?? 0}{" "}
                              messages
                            </span>


                            <span>
                              •
                            </span>


                            <span>

                              <Clock3
                                size={12}
                                className="inline mr-1"
                              />

                              {conversation.created_at
                                ? new Date(
                                    conversation.created_at
                                  ).toLocaleDateString()
                                : ""}

                            </span>

                          </div>

                        </div>

                      </button>


                      {/* ==================================
                          ACTIONS
                      ================================== */}

                      <div
                        className="
                          flex
                          items-center
                          gap-2
                        "
                      >

                        {/* DELETE */}

                        <button
                          type="button"
                          onClick={() =>
                            deleteConversation(
                              conversation.conversation_id
                            )
                          }
                          disabled={
                            deletingId ===
                            conversation.conversation_id
                          }
                          title="Delete conversation"
                          className="
                            shrink-0
                            w-10
                            h-10
                            rounded-xl
                            flex
                            items-center
                            justify-center
                            text-slate-500
                            hover:text-red-400
                            hover:bg-red-500/10
                            disabled:opacity-40
                            transition
                          "
                        >

                          <Trash2
                            size={17}
                          />

                        </button>


                        {/* OPEN */}

                        <button
                          type="button"
                          onClick={() =>
                            openConversation(
                              conversation.conversation_id
                            )
                          }
                          title="Open conversation"
                          className="
                            shrink-0
                            w-10
                            h-10
                            rounded-xl
                            flex
                            items-center
                            justify-center
                            text-slate-600
                            group-hover:text-indigo-400
                            hover:bg-indigo-500/10
                            transition
                          "
                        >

                          <ArrowRight
                            size={18}
                          />

                        </button>

                      </div>

                    </div>

                  </div>

                )
              )}

            </div>

          )}

      </div>

    </div>

  );

}


export default History;