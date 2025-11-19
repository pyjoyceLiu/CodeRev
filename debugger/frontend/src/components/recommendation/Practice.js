import React, { useState, useEffect } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import styles from "./Practice.module.css";

function Practice({ studentId, week, base_url, remedialContent }) {
  // 存儲學生的作答狀態
  const [questionStatus, setQuestionStatus] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

   // 確認是否為新格式 (single_choice)
   const isMultipleChoiceFormat = remedialContent?.gpt_content?.exercises?.type === "single_choice";

   // 取得練習題陣列
   const exercises = isMultipleChoiceFormat
     ? remedialContent?.gpt_content?.exercises?.questions || []
     : remedialContent?.gpt_content?.exercises || [];

  // 透過 API 獲取學生的作答歷史
  useEffect(() => {
    const fetchPracticeHistory = async () => {
      try {
        const response = await axios.get(`${base_url}recommendation/practice/history/${studentId}/${week}`);
        
        if (response.data.error) {
          setError(response.data.error);
        } else {
          setQuestionStatus(response.data.questions || []);
        }
  
      } catch (err) {
        console.error("Failed to fetch practice history:", err);
        setError("無法獲取作答狀態，請稍後再試。");
      } finally {
        setLoading(false);
      }
    };
  
    fetchPracticeHistory();
  }, [studentId, week]);


  // 如果資料尚未載入，顯示載入中的提示
  if (loading) return <div className={styles.loading}>載入中...</div>;
  
  // 如果發生錯誤，顯示錯誤訊息
  if (error) return <div className={styles.error}>{error}</div>;

  // 如果練習題內容為空，顯示無內容提示
  if (!exercises.length) {
    return <div className={styles.noContent}>目前無可用的練習題內容。</div>;
  }

  return (
    <div className={styles.practice}>
      <h3>練習題</h3>
      {questionStatus.map((q, index) => (
        <ExerciseItem
          key={index}
          questionIndex={q.question_index}
          status={q.status}
          attemptNumber={q.attempt_number || 0}
          exercise={exercises[q.question_index]} // 正確對應新舊格式
          studentId={studentId}
          week={week}
          base_url={base_url}
          setQuestionStatus={setQuestionStatus}
        />
      ))}
    </div>
  );
}
function ExerciseItem({ questionIndex, status, attemptNumber, exercise, studentId, week, base_url, setQuestionStatus }) {
  const isMultipleChoice = exercise?.options !== undefined;
  const [submitted, setSubmitted] = useState(false);
  const [isCorrect, setIsCorrect] = useState(status === "correct");
  const [canRetry, setCanRetry] = useState(status !== "correct");

  // 填空題狀態
  const [userAnswers, setUserAnswers] = useState(new Array(exercise.solution.length).fill(""));

  // 選擇題狀態
  const [selectedOption, setSelectedOption] = useState("");

  // 處理填空題輸入
  const handleInputChange = (idx, value) => {
    if (canRetry) {
      const newAnswers = [...userAnswers];
      newAnswers[idx] = value;
      setUserAnswers(newAnswers);
    }
  };

  // 處理選擇題選擇
  const handleOptionChange = (option) => {
    if (canRetry) {
      const optionLetter = option.split(".")[0]; // 取得 A, B, C, D
      setSelectedOption(optionLetter);
    }
  };

  // 提交答案
  const checkAnswers = async () => {
    let isAllCorrect = false;
    let submissionData = {
      student_id: studentId,
      week: week,
      question_index: questionIndex,
      attempt_number: attemptNumber + 1,
    };

    if (isMultipleChoice) {
      isAllCorrect = selectedOption === exercise.solution[0];
      submissionData.user_answers = [selectedOption];
      submissionData.correct_answers = exercise.solution;
    } else {
      isAllCorrect = userAnswers.every((answer, idx) => answer.trim() === exercise.solution[idx]);
      submissionData.user_answers = userAnswers;
      submissionData.correct_answers = exercise.solution;
    }

    setIsCorrect(isAllCorrect);
    setSubmitted(true);
    setCanRetry(!isAllCorrect);

    try {
      const response = await axios.post(`${base_url}recommendation/practice/submit`, submissionData);

      if (response.data.status === "correct") {
        setQuestionStatus((prev) =>
          prev.map((q) =>
            q.question_index === questionIndex ? { ...q, status: "correct" } : q
          )
        );
      }
    } catch (error) {
      console.error("Failed to submit practice attempt:", error);
    }
  };

  return (
    <div className={styles.exercise}>
      <h4>練習題 {questionIndex + 1}</h4>
      <div className={styles.description}>
        <ReactMarkdown>{exercise.description}</ReactMarkdown>
      </div>

      {/* 填空題 UI */}
      {!isMultipleChoice && (
        <pre className={styles.templateCode}>
          {exercise.template.split("<FILL_IN>").map((part, idx) => (
            <React.Fragment key={idx}>
              {part}
              {idx < exercise.solution.length && (
                <input
                  type="text"
                  value={isCorrect ? exercise.solution[idx] : userAnswers[idx]}
                  onChange={(e) => handleInputChange(idx, e.target.value)}
                  className={isCorrect ? styles.correctInput : styles.inputBox}
                  placeholder="請輸入答案"
                  readOnly={!canRetry}
                  disabled={isCorrect}
                />
              )}
            </React.Fragment>
          ))}
        </pre>
      )}

      {/* 選擇題 UI (radio button) */}
      {isMultipleChoice && (
        <div className={styles.optionsContainer}>
          {exercise.template && (
          <pre className={styles.templateCode}>
            <ReactMarkdown>{exercise.template}</ReactMarkdown>
          </pre>
          )}
          {exercise.options.map((option, idx) => {
            const optionLetter = option.split(".")[0];

            return (
              <div key={idx} className={styles.optionWrapper}>
                <label className={styles.optionLabel}>
                  <input
                    type="radio"
                    name={`question-${questionIndex}`}
                    value={optionLetter}
                    checked={isCorrect ? optionLetter === exercise.solution[0] : selectedOption === optionLetter}
                    onChange={() => handleOptionChange(option)}
                    disabled={isCorrect}
                  />
                  <span className={isCorrect && optionLetter === exercise.solution[0] ? styles.correctAnswer : ""}>
                    {option}
                  </span>
                </label>
              </div>
            );
          })}
        </div>
      )}

      {/* 顯示提交按鈕（如果尚未答對） */}
      {!isCorrect && (
        <button onClick={checkAnswers} className={styles.submitButton}>
          提交答案
        </button>
      )}

      {/* ✅ 顯示答對或答錯訊息 */}
      {submitted && (
        <div className={isCorrect ? styles.correctMessage : styles.wrongMessage}>
          {isCorrect ? "✅ 恭喜答對！" : "❌ 答錯了，請再試一次！"}
        </div>
      )}

      {/* ✅ 答對後顯示詳解 */}
      {isCorrect && (
        <div className={styles.explanation}>
          <h5>📌 解析</h5>
          <ReactMarkdown>{exercise.explanation}</ReactMarkdown>
        </div>
      )}
    </div>
  );
}



export default Practice;
