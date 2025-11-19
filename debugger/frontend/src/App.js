import React, { useState } from "react";
import LoginPage from "./pages/LoginPage";
import MainPage from "./pages/MainPage";
import RecommendationPage from "./pages/RecommendationPage";
import Header from "./components/Header";

function App() {
  const [student, setStudent] = useState(null); // 學生資訊
  const [currentPage, setCurrentPage] = useState("debugging"); // 頁面切換 (debugging/recommendation)

  // 登入後保存學生資訊
  const handleLogin = (studentInfo) => {
    setStudent(studentInfo);
    localStorage.setItem("student", JSON.stringify(studentInfo)); // 保存到 localStorage
  };

  // 登出功能
  const handleLogout = () => {
    setStudent(null);
    localStorage.removeItem("student"); // 清除 localStorage
  };

  return (
    <div className="App">
      {student ? (
        <>
          <Header
            student={student}
            currentPage={currentPage}
            onLogout={handleLogout}
            onPageChange={setCurrentPage}
          />
          {currentPage === "debugging" ? (
            <MainPage student={student} />
          ) : (
            <RecommendationPage student={student} />
          )}
        </>
      ) : (
        <LoginPage onLogin={handleLogin} />
      )}
    </div>
  );
}

export default App;
