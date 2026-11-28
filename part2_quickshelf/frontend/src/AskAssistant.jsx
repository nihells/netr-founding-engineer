import { useEffect, useRef, useState } from "react";

import {
  Sparkles,
  Send,
  LoaderCircle,
  AlertCircle,
  Clock,
  Database,
  Bot,
  UserRound,
  RotateCcw,
} from "lucide-react";

import { askAssistant } from "./api";

import "./AskAssistant.css";

const SUGGESTED_QUESTIONS = [
  "How did we do on protein bar this week?",
  "Which competitor performed best yesterday?",
  "Which keywords are losing visibility?",
  "Which products are out of stock in Pune?",
  "Why has our visibility declined?",
  "Can I trust the data for November 9, 2026?",
];

export default function AskAssistant({
  filters = {},
  reportingDay,
}) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastQuestion, setLastQuestion] = useState("");

  const controllerRef = useRef(null);
  const conversationRef = useRef(null);
  const busyRef = useRef(false);

  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  useEffect(() => {
    if (messages.length === 0) {
      return;
    }

    const conversation = conversationRef.current;

    if (!conversation) {
      return;
    }

    const frame = requestAnimationFrame(() => {
      conversation.scrollTo({
        top: conversation.scrollHeight,
        behavior: "smooth",
      });
    });

    return () => cancelAnimationFrame(frame);
  }, [messages, loading, error]);

  async function submitQuestion(value) {
    const text = value.trim();

    if (!text || busyRef.current || text.length > 1000) {
      return;
    }

    busyRef.current = true;

    const controller = new AbortController();

    controllerRef.current = controller;

    setLoading(true);
    setError("");
    setQuestion("");
    setLastQuestion(text);

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        text,
      },
    ]);

    try {
      const result = await askAssistant(
        {
          question: text,
          reporting_day: reportingDay,
          filters: {
            city: filters.city || null,
            keyword: filters.keyword || null,
            store_id: filters.store_id || null,
          },
        },
        {
          signal: controller.signal,
        }
      );

      if (controller.signal.aborted) {
        return;
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: result.answer,
          result,
        },
      ]);
    } catch (err) {
      if (err.name !== "AbortError") {
        setError(
          err.message || "Unable to complete the request."
        );
      }
    } finally {
      if (!controller.signal.aborted) {
        setLoading(false);
        busyRef.current = false;
      }
    }
  }

  function clearConversation() {
    if (busyRef.current) {
      return;
    }

    setMessages([]);
    setError("");
    setQuestion("");
    setLastQuestion("");
  }

  function handleSubmit(event) {
    event.preventDefault();
    submitQuestion(question);
  }

  return (
    <div className="ai-panel">
      <div className="ai-panel-header">
        <div className="ai-heading">
          <div className="ai-icon">
            <Sparkles size={23} />
          </div>

          <div>
            <h3>Peakfuel Intelligence Assistant</h3>
            <p>Ask questions about your collected data.</p>
          </div>
        </div>

        <button
          type="button"
          className="ai-clear-button"
          onClick={clearConversation}
          disabled={loading}
        >
          <RotateCcw size={15} />
          Clear
        </button>
      </div>

      <div className="ai-context">
        <Database size={16} />

        <span>
          Reporting date: <strong>{reportingDay}</strong>
        </span>

        <span>
          City: <strong>{filters.city || "All"}</strong>
        </span>

        <span>
          Keyword: <strong>{filters.keyword || "All"}</strong>
        </span>

        <span>
          Store: <strong>{filters.store_id || "All"}</strong>
        </span>
      </div>

      <div
        className="ai-conversation"
        aria-live="polite"
        ref={conversationRef}
      >
        {messages.length === 0 && (
          <div className="ai-welcome">
            <Sparkles size={34} />

            <h3>What would you like to know?</h3>

            <p>
              Explore visibility, competitors, stock availability
              and data quality using natural language.
            </p>

            <div className="ai-suggestions">
              {SUGGESTED_QUESTIONS.map((item) => (
                <button
                  type="button"
                  key={item}
                  disabled={loading}
                  onClick={() => submitQuestion(item)}
                >
                  {item}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            className={`ai-message ${message.role}`}
            key={index}
          >
            <div className="ai-message-avatar">
              {message.role === "user" ? (
                <UserRound size={18} />
              ) : (
                <Bot size={18} />
              )}
            </div>

            <div className="ai-message-content">
              <div className="ai-message-label">
                {message.role === "user"
                  ? "You"
                  : "Peakfuel AI"}
              </div>

              <div className="ai-message-text">
                {message.text}
              </div>

              {message.result && (
                <>
                  <div className="ai-response-meta">
                    <span>
                      <Clock size={13} />

                      {(
                        message.result.response_time_ms / 1000
                      ).toFixed(2)}{" "}
                      seconds
                    </span>

                    <span>{message.result.model}</span>
                  </div>

                  {message.result.current_period && (
                    <div className="ai-period">
                      Period:{" "}
                      {message.result.current_period.start_date}
                      {" to "}
                      {message.result.current_period.end_date}
                    </div>
                  )}

                  {message.result.evidence_ids?.length > 0 && (
                    <details className="ai-evidence">
                      <summary>
                        Supporting evidence (
                        {message.result.evidence_ids.length})
                      </summary>

                      {Object.entries(
                        message.result.evidence || {}
                      ).map(([id, evidence]) => (
                        <div
                          className="ai-evidence-item"
                          key={id}
                        >
                          <h4>
                            [{id}] {evidence.description}
                          </h4>

                          <pre>
                            {JSON.stringify(
                              evidence.data,
                              null,
                              2
                            )}
                          </pre>
                        </div>
                      ))}
                    </details>
                  )}

                  {message.result.methodology && (
                    <details className="ai-evidence">
                      <summary>Calculation methodology</summary>

                      {Object.entries(
                        message.result.methodology
                      ).map(([key, value]) => (
                        <div
                          className="ai-methodology-item"
                          key={key}
                        >
                          <strong>
                            {key.replaceAll("_", " ")}
                          </strong>

                          <p>{value}</p>
                        </div>
                      ))}
                    </details>
                  )}
                </>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="ai-loading" role="status">
            <LoaderCircle
              size={20}
              className="ai-spinner"
            />

            <div>
              <strong>Analyzing your data...</strong>

              <p>
                Interpreting your question and retrieving
                supporting evidence. Provider retries may
                increase response time.
              </p>
            </div>
          </div>
        )}

        {error && (
          <div className="ai-error" role="alert">
            <AlertCircle size={20} />

            <div>
              <strong>Unable to complete the request</strong>

              <p>{error}</p>

              <button
                type="button"
                onClick={() => submitQuestion(lastQuestion)}
                disabled={loading || !lastQuestion}
              >
                Try again
              </button>
            </div>
          </div>
        )}
      </div>

      <form
        className="ai-input-form"
        onSubmit={handleSubmit}
      >
        <input
          type="text"
          aria-label="Ask Peakfuel AI a question"
          placeholder="Ask about visibility, stock, competitors..."
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          disabled={loading}
          maxLength={1000}
        />

        <button
          type="submit"
          disabled={loading || !question.trim()}
        >
          {loading ? (
            <LoaderCircle
              size={18}
              className="ai-spinner"
            />
          ) : (
            <Send size={18} />
          )}

          <span>Ask AI</span>
        </button>
      </form>

      <div className="ai-footer">
        AI-generated answers may contain errors.
        Verify important findings using supporting evidence.
        Each question is interpreted independently.
      </div>
    </div>
  );
}