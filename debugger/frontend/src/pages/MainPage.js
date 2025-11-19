import React, { useState, useEffect } from "react";
import Sidebar from "../components/debugging/Sidebar";
import ProblemView from "../components/debugging/ProblemView";
import CodeView from "../components/debugging/CodeView";
import Feedback from "../components/debugging/Feedback";
import axios from "axios";
import styles from './MainPage.module.css';
import API_BASE_URL from ".././config";

function MainPage({ student, onLogout }) {
  const [selectedProblem, setSelectedProblem] = useState(null); // 當前選中的題目 ID
  const [studentCode, setStudentCode] = useState(null); // 學生程式碼
  const [Result, setResult] = useState(null); // 執行結果
  const [loading, setLoading] = useState(false); // 請求狀態
  const [currentPage, setCurrentPage] = useState("debugging"); // 當前頁面
  const [status, setStatus] = useState(null); // 存儲 status（用於判斷 HELP 按鈕是否禁用）


  // 封裝刷新邏輯
  const fetchStudentData = async (problemId) => {
    setLoading(true);
    try {
      const response = await axios.get(
        `${API_BASE_URL}student_code/${student.stu_id}/${problemId}`
      );
      const { status, data  } = response.data;
      setStatus(status); // 根據 status 判斷 HELP 按鈕是否禁用
      if (status === "success" || status === "code_accepted") {
        setStudentCode(data.code);
        setResult(data.result);   
      }else if (status === "no_code") {
        setStudentCode("尚未撰寫程式碼");
        setResult(null); // 沒有程式碼時不顯示錯誤訊息
      } else {
        setStudentCode("未知錯誤");
        setResult("未知錯誤");
      }

    } catch (err) {
      setStudentCode("系統異常，請稍後再試");
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  // 當選擇題目時自動刷新
  useEffect(() => {
    // 每次題目變動時清空程式碼和錯誤訊息
    setStudentCode(null);
    setResult(null);
    if (selectedProblem) {
      fetchStudentData(selectedProblem);
    }
  }, [selectedProblem]);
 
  return (
    <div className={styles.mainPage}>
      <div className={styles.content}>
        {currentPage === "debugging" && (
          <>
            <div className={styles.sidebar}>
              <Sidebar 
              onProblemSelect={setSelectedProblem} 
              base_url={API_BASE_URL}
              />
            </div>
            <div className={styles.problemView}>
              <ProblemView problemId={selectedProblem}
              base_url={API_BASE_URL}
              />
            </div>
            <div className={styles.feedback}>
              <CodeView
                studentCode={studentCode}
                result={Result}
              />
              <Feedback
                student={student}
                problemId={selectedProblem}
                studentCode={studentCode}
                result={Result}
                base_url={API_BASE_URL}
                onRefresh={() => fetchStudentData(selectedProblem)} // 傳遞刷新邏輯
                loading={loading} // 傳遞加載狀態
                status={status} // 傳遞 status 以便控制 HELP 按鈕
              />
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default MainPage;
