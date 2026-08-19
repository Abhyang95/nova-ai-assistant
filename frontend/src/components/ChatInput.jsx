import {
  useState,
  useRef,
  useEffect,
} from "react";

import {
  Send,
  Paperclip,
} from "lucide-react";


function ChatInput({
  onSend,
  loading,
}) {

  const [
    message,
    setMessage,
  ] = useState("");

  const textareaRef =
    useRef(null);


  // ==========================================================
  // AUTO RESIZE
  // ==========================================================

  useEffect(() => {

    const textarea =
      textareaRef.current;

    if (!textarea) {
      return;
    }

    textarea.style.height =
      "auto";

    textarea.style.height =
      `${Math.min(
        textarea.scrollHeight,
        128
      )}px`;

  }, [
    message,
  ]);


  // ==========================================================
  // SEND
  // ==========================================================

  const handleSend =
    () => {

      const trimmedMessage =
        message.trim();

      if (
        !trimmedMessage ||
        loading
      ) {

        return;
      }

      onSend(
        trimmedMessage
      );

      setMessage("");

      setTimeout(
        () => {

          textareaRef.current?.focus();

        },
        0
      );
    };


  // ==========================================================
  // KEYBOARD
  // ==========================================================

  const handleKeyDown =
    (event) => {

      if (
        event.key ===
        "Enter" &&
        !event.shiftKey
      ) {

        event.preventDefault();

        handleSend();
      }
    };


  return (

    <div
      className="
        shrink-0
        border-t
        border-slate-800
        bg-slate-950/95
        backdrop-blur-xl
        px-6
        py-5
      "
    >

      <div
        className="
          max-w-4xl
          mx-auto
        "
      >

        <div
          className="
            flex
            items-end
            gap-3
            bg-slate-900
            border
            border-slate-800
            rounded-2xl
            p-3
            focus-within:border-indigo-500/60
            transition
          "
        >

          {/* =================================================
              ATTACHMENT
          ================================================= */}

          <button
            type="button"
            title="Attach file"
            disabled={loading}
            className="
              shrink-0
              w-10
              h-10
              rounded-xl
              flex
              items-center
              justify-center
              text-slate-400
              hover:text-white
              hover:bg-slate-800
              disabled:opacity-40
              disabled:cursor-not-allowed
              transition
            "
          >

            <Paperclip
              size={18}
            />

          </button>


          {/* =================================================
              TEXTAREA
          ================================================= */}

          <textarea
            ref={
              textareaRef
            }

            value={
              message
            }

            onChange={
              (event) =>
                setMessage(
                  event.target.value
                )
            }

            onKeyDown={
              handleKeyDown
            }

            placeholder="Message Nova..."

            rows={1}

            disabled={
              loading
            }

            className="
              flex-1
              min-w-0
              resize-none
              bg-transparent
              text-white
              placeholder:text-slate-500
              outline-none
              py-2
              px-1
              max-h-32
              overflow-y-auto
              leading-6
              disabled:opacity-50
            "
          />


          {/* =================================================
              SEND
          ================================================= */}

          <button
            type="button"

            onClick={
              handleSend
            }

            disabled={
              !message.trim() ||
              loading
            }

            title="Send message"

            className="
              shrink-0
              w-10
              h-10
              rounded-xl
              bg-indigo-600
              hover:bg-indigo-500
              active:scale-95
              disabled:bg-slate-800
              disabled:text-slate-600
              flex
              items-center
              justify-center
              transition
            "
          >

            <Send
              size={18}
            />

          </button>

        </div>


        {/* ==================================================
            DISCLAIMER
        ================================================== */}

        <p
          className="
            text-center
            text-[11px]
            text-slate-600
            mt-2.5
          "
        >

          Nova can make mistakes.
          Verify important information.

        </p>

      </div>

    </div>
  );
}


export default ChatInput;