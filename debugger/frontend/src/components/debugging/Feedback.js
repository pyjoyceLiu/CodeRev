import React, { useState, useEffect } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { vscDarkPlus } from "react-syntax-highlighter/dist/esm/styles/prism";
import styles from "./Feedback.module.css";

function Feedback({ student, problemId, studentCode, result, status, onRefresh, loading, base_url }) {
  const [gptFeedback, setGptFeedback] = useState(null);
  const [isFetchingFeedback, setIsFetchingFeedback] = useState(false);
  const [userFeedback, setUserFeedback] = useState(null);
  const [error, setError] = useState(null);
  const [isRefreshDisabled, setIsRefreshDisabled] = useState(false);

  useEffect(() => {
    setGptFeedback(null);
    setError(null);
    setUserFeedback(null);
  }, [problemId, studentCode]);

  const fetchGPTFeedback = async () => {
    if (!student || !problemId || !studentCode) {
      setError("學生資訊、題目 ID 或程式碼不可為空");
      return;
    }

    setIsFetchingFeedback(true);
    setError(null);

    try {
      const response = await axios.post(`${base_url}/feedback/gpt`, {
        student_id: student.stu_id,
        problem_id: problemId,
        student_code: studentCode,
        result: result,
      });

      setGptFeedback(response.data.gpt_feedback || "未接收到 GPT 回饋");
    } catch (err) {
      setError("無法獲取 GPT 回饋，請稍後再試。");
    } finally {
      setIsFetchingFeedback(false);
    }
  };

  const handleUserFeedback = async (feedbackType) => {
    try {
      await axios.post(`${base_url}/feedback/user`, {
        student_id: student.stu_id,
        problem_id: problemId,
        user_feedback: feedbackType,
      });

      // 只能在 like 和 dislike 之間切換，不能回到 null
      setUserFeedback(feedbackType);
    } catch {
      setError("無法保存反饋，請稍後再試。");
    }
  };

  const handleRefresh = () => {
    setIsRefreshDisabled(true);
    onRefresh();
    setTimeout(() => {
      setIsRefreshDisabled(false);
    }, 1000);
  };

  return (
    <div className={styles.feedback}>
      <div className={styles.buttonGroup}>
        <button
          onClick={handleRefresh}
          className={styles.refreshButton}
          disabled={loading || isRefreshDisabled}
        >
          {loading ? "Loading..." : "Refresh"}
        </button>

        <button
          onClick={fetchGPTFeedback}
          className={`${styles.helpButton} ${isFetchingFeedback ? styles.loading : ""}`}
          disabled={status === "no_code" || isFetchingFeedback ||status === "code_accepted"}
        >
          {isFetchingFeedback ? "生成回饋中…" : "Help"}
        </button>
      </div>

      {gptFeedback && (
        <div className={styles.gptFeedback}>
          <h3>Feedback</h3>
          <ReactMarkdown
            children={gptFeedback}
            components={{
              code({ node, inline, className, children, ...props }) {
                const match = /language-(\w+)/.exec(className || "");
                return !inline && match ? (
                  <SyntaxHighlighter
                    children={String(children).replace(/\n$/, "")}
                    style={vscDarkPlus}
                    language={match[1]}
                    PreTag="div"
                    {...props}
                  />
                ) : (
                  <code className={className} {...props}>
                    {children}
                  </code>
                );
              },
            }}
          />
          <div className={styles.feedbackActions}>
            <button
              onClick={() => handleUserFeedback("like")}
              className={`${styles.likeButton} ${userFeedback === "like" ? styles.selected : userFeedback === "dislike" ? styles.disabled : ""}`}
            >
              👍 有幫助
            </button>
            <button
              onClick={() => handleUserFeedback("dislike")}
              className={`${styles.dislikeButton} ${userFeedback === "dislike" ? styles.selected : userFeedback === "like" ? styles.disabled : ""}`}
            >
              👎 無幫助
            </button>
          </div>
        </div>
      )}

      {error && <p className={styles.error}>{error}</p>}
    </div>
  );
}

export default Feedback;
