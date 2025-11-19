import React from "react";
import ReactMarkdown from "react-markdown"; // 用於解析 Markdown
import styles from "./CodeAnalysis.module.css";

function CodeAnalysis({ remedialContent }) {
  if (!remedialContent) {
    return (
      <div className={styles.noContent}>
        補救教材尚未生成，請稍後再試。
      </div>
    );
  }

  const lectureNotes = remedialContent?.gpt_content?.lecture_notes || [];

  if (!lectureNotes || lectureNotes.length === 0) {
    return (
      <div className={styles.noContent}>
        無可用的錯誤分析內容。
      </div>
    );
  }

  return (
    <div className={styles.codeAnalysis}>
      <h3>回顧錯誤</h3>
      {lectureNotes.map((note, index) => (
        <div key={index} className={styles.note}>
          <h4>錯誤內容 {index + 1}</h4>
          <div className={styles.codeContainer}>
            {/* 左側錯誤程式碼 */}
            <div className={styles.codeBlock}>
              <h5>錯誤程式碼：</h5>
              <ReactMarkdown className={styles.errorCode}>
                {note.original_code}
              </ReactMarkdown>
            </div>
            {/* 右側修正程式碼 */}
            <div className={styles.codeBlock}>
              <h5>修正程式碼：</h5>
              <ReactMarkdown className={styles.fixedCode}>
                {note.fixed_code}
              </ReactMarkdown>
            </div>
          </div>
          {/* 解說內容 */}
          <div className={styles.explanation}>
            <h5>說明：</h5>
            <ReactMarkdown>{note.explanation}</ReactMarkdown>
          </div>
        </div>
      ))}
    </div>
  );
}

export default CodeAnalysis;
