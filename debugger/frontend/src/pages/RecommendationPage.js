import React, { useState, useEffect } from "react";
import RecommendationSidebar from "../components/recommendation/Sidebar";
import ConceptMap from "../components/recommendation/ConceptMap";
import ErrorStats from "../components/recommendation/ErrorStats";
import CodeAnalysis from "../components/recommendation/CodeAnalysis";
import Practice from "../components/recommendation/Practice";
import Feedback from "../components/recommendation/Feedback";
import styles from "./RecommendationPage.module.css";
import axios from "axios";
import API_BASE_URL from ".././config";

function RecommendationPage({ student, onLogout }) {
  // 狀態管理
  const [selectedWeek, setSelectedWeek] = useState(1); // 預設週次
  const [loading, setLoading] = useState(false); // 加載或生成中狀態
  const [status, setStatus] = useState(""); // 生成狀態
  const [remedialContent, setRemedialContent] = useState(null); // 補救內容
  const [error, setError] = useState(null); // 錯誤信息
  const [errors, setErrors] = useState([]); // 錯誤統計資料  
  const [answeredCorrectly, setAnsweredCorrectly] = useState(false); // 記錄是否答對



  // 查詢是否有錯誤統計
  const fetchErrorsStatus = async (studentId, week) => {
    console.log("[fetchErrorsStatus] Start fetching for studentId:", studentId, "week:", week);
    try {
      const response = await axios.get(
        `${API_BASE_URL}recommendation/errors/${studentId}/${week}`
      );
      console.log("[fetchErrorsStatus] Response:", response.data);
      if (response.data.errors && response.data.errors.error_stats && Object.keys(response.data.errors.error_stats).length > 0) {
        console.log("[fetchErrorsStatus] Found errors, returning true.");
        return true; // 有錯誤統計
      } else {
        console.log("[fetchErrorsStatus] No errors found, returning false.");
        return false; // 無錯誤統計
      }
    } catch (err) {
      console.error("[fetchErrorsStatus] Failed to fetch errors:", err);
      setError("無法獲取錯誤統計資料，請稍後再試。");
      return false; // 發生錯誤時返回 false
    }
  };

  // 查詢錯誤統計
  const fetchErrors = async (studentId, week) => {
    try {
      const response = await axios.get(
        `${API_BASE_URL}recommendation/errors/${studentId}/${week}`
      );
      console.log("[fetchErrors] Response:", response.data);
  
      if (response.data.errors && response.data.errors.error_stats) {
        // 轉換成前端可用格式
        const formattedErrors = Object.entries(response.data.errors.error_stats).map(([type, count]) => ({
          type: type || "未知錯誤",
          count: count || 0,
        }));
        setErrors(formattedErrors);
      } else {
        console.warn("[fetchErrors] No error statistics found.");
        setErrors([]);
      }
    } catch (err) {
      console.error("[fetchErrors] Failed to fetch errors:", err);
      setError("無法獲取錯誤統計資料，請稍後再試。");
    }
  };
  

  // 查詢補救教材生成狀態
  const fetchStatus = async (studentId, week) => {
    // console.log("[fetchStatus] Start fetching status for studentId:", studentId, "week:", week);
    try {
      const response = await axios.get(`${API_BASE_URL}recommendation/remedial-content/status/${studentId}/${week}`);
      // console.log("[fetchStatus] Response:", response.data);
  
      if (response.data && response.data.status) {
        setStatus(response.data.status); // 更新狀態
        return response.data.status; // 返回狀態
      } else {
        console.warn("[fetchStatus] No status found in response.");
        return null; // 沒有狀態時返回 null
      }
    } catch (err) {
      console.error("[fetchStatus] Failed to fetch status:", err);
      setError("無法獲取補救教材生成狀態，請稍後再試。");
      return null; // 發生錯誤時返回 null
    }
  };

  // 拉取補救教材內容
  const fetchContent = async (studentId, week) => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}recommendation/remedial-content/${studentId}/${week}`);
      console.log("[fetchContent] API Response:", response.data);
      console.log("[fetchContent] API Raw Response:", response.data); // 🔍 直接查看 API 回應

    if (response.data) {
      console.log("[fetchContent] Extracting remedial content...");
      console.log("[fetchContent] gpt_concepts:", response.data.gpt_concepts);
      console.log("[fetchContent] learned_concepts:", response.data.learned_concepts);

      // ✅ 檢查 gpt_concepts 是否存在，若不存在則提供預設值 []
      const remedialData = {
        gpt_concepts: response.data.gpt_concepts || [],  // 防止 undefined
        learned_concepts: response.data.learned_concepts || [],
        gpt_content: response.data.gpt_content || {}     // 確保結構完整
      };
      setRemedialContent(remedialData);  // 更新 state
            } else {
        console.error("[fetchContent] API Response Missing Key Data");
        setError("補救教材資料錯誤，請稍後再試。");
      }
    } catch (err) {
      console.error("[fetchContent] Failed to fetch content:", err);
      setError("無法獲取補救教材內容，請稍後再試。");
    } finally {
      setLoading(false);
    }
  };

  // 生成補救教材
  const generateContent = async (studentId, week) => {
    setLoading(true);
    try {
      await axios.post(`${API_BASE_URL}recommendation/remedial-content/generate/${studentId}/${week}`);
      const updatedStatus = await fetchStatus(studentId, week);
      if (updatedStatus === "generated") {
        setStatus("generated");
        await fetchContent(studentId, week); // 直接拉取內容
      } else {
        setError("補救教材生成失敗，請稍後再試。");
      }
    } catch (err) {
      console.error("[generateContent] Failed to generate content:", err);
      setError("無法生成補救教材，請稍後再試。");
    } finally {
      setLoading(false);
    }
  };
  
  useEffect(() => {
    console.log("[useEffect] Running effect for student:", student, "week:", selectedWeek);
    if (!student || !student.stu_id) {
      console.error("[useEffect] Student ID is undefined!");
      setError("學生資訊無法加載，請重新登入或稍後再試。");
      return;
    }
  
    const studentId = student.stu_id;
  
    const fetchData = async () => {
      console.log("[fetchData] Fetching errors...");
      const hasErrors = await fetchErrorsStatus(studentId, selectedWeek);
      console.log("[fetchData] hasErrors:", hasErrors);
  
      if (!hasErrors) {
        console.log("[fetchData] No errors this week. Stopping further actions.");
        setErrors([]); // 清空錯誤統計資料
        setRemedialContent(null); // 確保狀態更新
        setLoading(false); // 停止加載狀態
        return;
      } else {
        console.log("[fetchData] Has errors this week, fetching remedial content...");
        fetchErrors(studentId, selectedWeek);
      }
  
      console.log("[fetchData] Fetching remedial content status...");
      const currentStatus = await fetchStatus(studentId, selectedWeek);
      console.log("[fetchData] currentStatus:", currentStatus);
  
      if (currentStatus === "generated") {
        console.log("[fetchData] Remedial content already generated, fetching content...");
        await fetchContent(studentId, selectedWeek);
      } else {
        console.warn("[fetchData] No remedial content found in database.");
        setRemedialContent(null); // 確保顯示「無補救內容」
      }
    };
  
    fetchData();
  }, [student, selectedWeek]); // 只監聽 student 與週次
  

  //   fetchStatus(studentId, selectedWeek);
  //   fetchErrors(studentId, selectedWeek);
  //   if (status === "generated") {
  //     fetchContent(studentId, selectedWeek);
  //   } else if (status === "not_generated") {
  //     generateContent(studentId, selectedWeek);
  //   }
  // }, [selectedWeek, status]);

  return (
    <div className={styles.recommendationPage}>
      <div className={styles.container}>
        {/* Sidebar */}
        <div className={styles.sidebar}>
          <RecommendationSidebar
            selectedWeek={selectedWeek}
            onSelectWeek={(week) => {
              setSelectedWeek(week);
              setRemedialContent(null);
              setStatus("");
              setError(null);
              setAnsweredCorrectly(false);
            }}
          />
        </div>

        {/* Main Content */}
        <div className={styles.content}>
          {loading ? (
            <div className={styles.loading}>補救教材加載中，請稍候...</div>
          ) : error ? (
            <div className={styles.error}>{error}</div>
          ) : errors.length === 0 ? (
            <div className={styles.noContent}>本週無錯誤紀錄。</div>
          ) : remedialContent ? (
            <>
              <div className={styles.section}>
                <ConceptMap remedialContent={remedialContent} />
              </div>
              <div className={styles.section}>
                <ErrorStats errors={errors} />
              </div>
              <div className={styles.section}>
                <CodeAnalysis remedialContent={remedialContent} />
              </div>
              <div className={styles.section}>
              <Practice
                  remedialContent={remedialContent}
                  studentId={student.stu_id}
                  week={selectedWeek}
                  answeredCorrectly={answeredCorrectly}
                  setAnsweredCorrectly={setAnsweredCorrectly}
                  base_url={API_BASE_URL} 
                />
              </div>
              <div className={styles.feedbackSection}>
                <Feedback 
                  studentId={student.stu_id} 
                  week={selectedWeek} 
                  base_url={API_BASE_URL} 
                />
              </div>
            </>
          ) : (
            <div className={styles.noContent}>本週無補救內容。</div>
          )}
        </div>
      </div>
    </div>
  );
}

export default RecommendationPage;
