import {
  useEffect,
  useRef,
  useState,
} from "react";

import {
  useNavigate,
  useParams,
} from "react-router-dom";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import ChatWindow from "../components/ChatWindow";
import ChatInput from "../components/ChatInput";


// ==========================================================
// BACKEND API URL
// ==========================================================

const API_BASE_URL =
  import.meta.env.VITE_API_URL;


// ==========================================================
// SAFETY CHECK
// ==========================================================

if (!API_BASE_URL) {
  console.error(
    "VITE_API_URL is not configured."
  );
}


function Home() {

  const {
    conversationId,
  } = useParams();

  const navigate =
    useNavigate();


  const [
    messages,
    setMessages,
  ] = useState([]);


  const [
    loading,
    setLoading,
  ] = useState(false);


  const [
    loadingConversation,
    setLoadingConversation,
  ] = useState(false);


  // ==========================================================
  // AUTO SCROLL
  // ==========================================================

  const chatContainerRef =
    useRef(null);

  const bottomRef =
    useRef(null);


  // ==========================================================
  // TRACK NEWLY CREATED CONVERSATION
  // ==========================================================

  const newlyCreatedConversation =
    useRef(null);


  // ==========================================================
  // AUTO SCROLL TO BOTTOM
  // ==========================================================

  useEffect(() => {

    if (loadingConversation) {
      return;
    }

    requestAnimationFrame(() => {

      bottomRef.current?.scrollIntoView({
        behavior: "smooth",
        block: "end",
      });

    });

  }, [
    messages,
    loading,
    loadingConversation,
  ]);


  // ==========================================================
  // LOAD EXISTING CONVERSATION
  // ==========================================================

  useEffect(() => {

    /*
     * IMPORTANT:
     *
     * We intentionally do NOT call setMessages([])
     * synchronously here when conversationId is missing.
     *
     * The newChat() function already clears messages
     * before navigating to /chat.
     */

    if (!conversationId) {
      return;
    }


    // ========================================================
    // SKIP RELOADING A NEWLY CREATED CHAT
    // ========================================================

    if (
      newlyCreatedConversation.current ===
      conversationId
    ) {

      newlyCreatedConversation.current =
        null;

      return;
    }


    const controller =
      new AbortController();


    // ========================================================
    // LOAD CONVERSATION
    // ========================================================

    const loadConversation =
      async () => {

        try {

          setLoadingConversation(
            true
          );


          // ==================================================
          // PRODUCTION BACKEND URL
          // ==================================================

          const response =
            await fetch(
              `${API_BASE_URL}/history/${encodeURIComponent(
                conversationId
              )}`,
              {
                signal:
                  controller.signal,
              }
            );


          // ==================================================
          // HTTP ERROR
          // ==================================================

          if (!response.ok) {

            throw new Error(
              `HTTP ${response.status}`
            );

          }


          // ==================================================
          // PARSE RESPONSE
          // ==================================================

          const data =
            await response.json();


          if (
            controller.signal.aborted
          ) {

            return;

          }


          // ==================================================
          // NORMALIZE MESSAGES
          // ==================================================

          const loadedMessages =
            Array.isArray(
              data.messages
            )
              ? data.messages
              : [];


          const normalizedMessages =
            loadedMessages.map(
              (
                item,
                index
              ) => {

                return {

                  id:
                    item.id ||
                    item.message_id ||
                    `history-${conversationId}-${index}`,

                  role:
                    item.role ===
                    "assistant"
                      ? "assistant"
                      : "user",

                  content:
                    item.content ||
                    "",

                  tool_events:
                    Array.isArray(
                      item.tool_events
                    )
                      ? item.tool_events
                      : [],

                };

              }
            );


          setMessages(
            normalizedMessages
          );


        } catch (error) {

          // ==================================================
          // IGNORE ABORT
          // ==================================================

          if (
            error.name ===
            "AbortError"
          ) {

            return;

          }


          console.error(
            "Conversation loading error:",
            error
          );


          setMessages([]);


        } finally {

          if (
            !controller.signal.aborted
          ) {

            setLoadingConversation(
              false
            );

          }

        }

      };


    loadConversation();


    // ========================================================
    // CLEANUP
    // ========================================================

    return () => {

      controller.abort();

    };

  }, [
    conversationId,
  ]);


  // ==========================================================
  // SEND MESSAGE
  // ==========================================================

  const sendMessage =
    async (
      message
    ) => {

      // ======================================================
      // VALIDATION
      // ======================================================

      if (
        !message ||
        !message.trim() ||
        loading ||
        loadingConversation
      ) {

        return;

      }


      // ======================================================
      // DETERMINE ACTIVE CONVERSATION
      // ======================================================

      let activeConversationId =
        conversationId;


      // ======================================================
      // CREATE NEW CONVERSATION ID
      // ======================================================

      if (
        !activeConversationId
      ) {

        activeConversationId =
          crypto.randomUUID();


        newlyCreatedConversation.current =
          activeConversationId;


        navigate(
          `/chat/${activeConversationId}`,
          {
            replace: true,
          }
        );

      }


      // ======================================================
      // ADD USER MESSAGE IMMEDIATELY
      // ======================================================

      const userMessage = {

        id:
          `temp-user-${Date.now()}`,

        role:
          "user",

        content:
          message,

        tool_events:
          [],

      };


      setMessages(
        previous => [
          ...previous,
          userMessage,
        ]
      );


      // ======================================================
      // START LOADING
      // ======================================================

      setLoading(
        true
      );


      try {

        // ====================================================
        // BACKEND REQUEST
        // ====================================================

        const response =
          await fetch(
            `${API_BASE_URL}/chat/`,
            {
              method:
                "POST",

              headers: {
                "Content-Type":
                  "application/json",
              },

              body:
                JSON.stringify({

                  message:
                    message,

                  conversation_id:
                    activeConversationId,

                }),

            }
          );


        // ====================================================
        // CHECK HTTP RESPONSE
        // ====================================================

        if (!response.ok) {

          const errorText =
            await response.text();


          console.error(
            "Backend error:",
            errorText
          );


          throw new Error(
            `HTTP ${response.status}`
          );

        }


        // ====================================================
        // PARSE JSON
        // ====================================================

        const data =
          await response.json();


        // ====================================================
        // DEBUG
        // ====================================================

        console.log(
          "Nova response:",
          data
        );


        console.log(
          "Tool events:",
          data.tool_events
        );


        // ====================================================
        // CREATE AI MESSAGE
        // ====================================================

        const aiMessage = {

          id:
            `temp-ai-${Date.now()}`,

          role:
            "assistant",

          content:
            data.answer ||
            "Nova returned an empty response.",

          tool_events:
            Array.isArray(
              data.tool_events
            )
              ? data.tool_events
              : [],

        };


        // ====================================================
        // ADD AI MESSAGE
        // ====================================================

        setMessages(
          previous => [
            ...previous,
            aiMessage,
          ]
        );


      } catch (error) {

        // ====================================================
        // CHAT ERROR
        // ====================================================

        console.error(
          "Chat error:",
          error
        );


        setMessages(
          previous => [
            ...previous,

            {

              id:
                `error-${Date.now()}`,

              role:
                "assistant",

              content:
                "❌ Something went wrong while contacting Nova.",

              tool_events:
                [],

            },

          ]
        );


      } finally {

        // ====================================================
        // STOP LOADING
        // ====================================================

        setLoading(
          false
        );

      }

    };


  // ==========================================================
  // NEW CHAT
  // ==========================================================

  const newChat =
    () => {

      newlyCreatedConversation.current =
        null;


      // Clear current chat BEFORE navigation.

      setMessages([]);


      setLoading(
        false
      );


      setLoadingConversation(
        false
      );


      navigate(
        "/chat"
      );

    };


  // ==========================================================
  // RENDER
  // ==========================================================

  return (

    <div
      className="
        flex
        h-screen
        bg-slate-950
        text-white
        overflow-hidden
      "
    >

      {/* ======================================================
          SIDEBAR
      ====================================================== */}

      <Sidebar
        onNewChat={
          newChat
        }
      />


      {/* ======================================================
          MAIN AREA
      ====================================================== */}

      <div
        className="
          flex
          flex-col
          flex-1
          min-w-0
        "
      >

        {/* ====================================================
            NAVBAR
        ==================================================== */}

        <Navbar />


        {/* ====================================================
            CHAT CONTENT
        ==================================================== */}

        <div
          ref={chatContainerRef}
          className="
            flex-1
            overflow-y-auto
            scroll-smooth
          "
        >

          {loadingConversation ? (

            <div
              className="
                h-full
                flex
                items-center
                justify-center
                text-slate-500
              "
            >

              Loading conversation...

            </div>

          ) : (

            <ChatWindow
              messages={
                messages
              }

              loading={
                loading
              }
            />

          )}


          {/* ==================================================
              AUTO-SCROLL ANCHOR
          ================================================== */}

          <div
            ref={bottomRef}
            className="h-px w-full"
          />

        </div>


        {/* ====================================================
            CHAT INPUT
        ==================================================== */}

        <ChatInput
          onSend={
            sendMessage
          }

          loading={
            loading ||
            loadingConversation
          }
        />

      </div>

    </div>

  );

}


export default Home;