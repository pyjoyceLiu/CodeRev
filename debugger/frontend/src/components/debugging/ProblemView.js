import React, { useEffect, useState } from "react";
import axios from "axios";
import styles from "./ProblemView.module.css";

function ProblemView({ problemId , base_url}) {
  const [problem, setProblem] = useState(null); // 存儲題目詳細資訊
  const [error, setError] = useState(null); // 存儲錯誤訊息

  // 當 problemId 改變時請求資料
  useEffect(() => {
    if (!problemId) {
      setProblem(null);
      setError(null);
      return;
    }

    async function fetchProblem() {
      try {
        const response = await axios.get(
          `${base_url}/problems/${problemId}`
        );
        setProblem(response.data);
        setError(null);
      } catch (err) {
        console.error("Error fetching problem:", err);
        setError("Failed to load problem details");
      }
    }

    fetchProblem();
  }, [problemId]);

  // 如果沒有選擇題目
  if (!problemId) {
    return <div className={styles.problemView}>請選擇題目</div>;
  }

  // 如果出現錯誤
  if (error) {
    return <div className={`${styles.problemView} ${styles.error}`}>{error}</div>;
  }

  // 如果資料尚未載入
  if (!problem) {
    return <div className={styles.problemView}>載入中...</div>;
  }

  return (
    <div className={styles.problemView}>
      <h2 className={styles.title}>
        {problem._id} {problem.title}
      </h2>
      <div className={styles.section}>
        <h3>Description</h3>
        <p dangerouslySetInnerHTML={{ __html: problem.description }} />
      </div>
      <div className={styles.section}>
        <h3>Input</h3>
        <p dangerouslySetInnerHTML={{ __html: problem.input_description }} />
      </div>
      <div className={styles.section}>
        <h3>Output</h3>
        <p dangerouslySetInnerHTML={{ __html: problem.output_description }} />
      </div>
      <div className={styles.section}>
        {problem.samples.map((sample, index) => (
          <div key={index} className={styles.example}>
            <h3>Example {index + 1}</h3>
            <div className={styles.exampleRow}>
              <div className={styles.exampleColumn}>
                <strong>Input:</strong>
                <pre>{sample.input}</pre>
              </div>
              <div className={styles.exampleColumn}>
                <strong>Output:</strong>
                <pre>{sample.output}</pre>
              </div>
            </div>
          </div>
        ))}
      </div>
      {problem.hint && (
        <div className={`${styles.section} ${styles.hint}`}>
          <h3>Hint</h3>
          <p dangerouslySetInnerHTML={{ __html: problem.hint }} />
        </div>
      )}
    </div>
  );
}

export default ProblemView;
