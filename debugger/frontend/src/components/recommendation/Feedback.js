import React, { useState } from "react";
import styles from "./Feedback.module.css";
import axios from "axios";

function Feedback({ studentId, week, base_url }) {
  const [feedback, setFeedback] = useState(null); // 初始為 null，但選擇後只能在 like / dislike 之間切換
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const submitFeedback = async (value) => {
    setLoading(true);
    setError(null);

    try {
      await axios.post(`${base_url}recommendation/remedial-content/feedback`, {
        student_id: studentId,
        week: week,
        feedback: value,
      });

      setFeedback(value); // 更新回饋狀態
    } catch (err) {
      console.error("Failed to submit feedback:", err);
      setError("無法提交反饋，請稍後再試。");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.feedback}>
      <h3>是否有幫助</h3>
      <div className={styles.buttons}>
        <button
          className={`${styles.likeButton} ${feedback === "like" ? styles.selected : feedback === "dislike" ? styles.dimmed : ""}`}
          onClick={() => submitFeedback("like")}
          disabled={loading}
        >
          👍 有幫助
        </button>
        <button
          className={`${styles.dislikeButton} ${feedback === "dislike" ? styles.selected : feedback === "like" ? styles.dimmed : ""}`}
          onClick={() => submitFeedback("dislike")}
          disabled={loading}
        >
          👎 無幫助
        </button>
      </div>
      {error && <p className={styles.error}>{error}</p>}
    </div>
  );
}

export default Feedback;
