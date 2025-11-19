import React, { useState } from "react";
import axios from "axios";
import styles from "./LoginPage.module.css";
import API_BASE_URL from ".././config";



function LoginPage({ onLogin }) {
  const [stuId, setStuId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false); // 加載狀態

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const response = await axios.post(`${API_BASE_URL}auth/login`, { // 本地端測試
        stu_id: stuId,
        password: password,
      });
      onLogin(response.data.student); // 登入成功後傳回學生資訊
    } catch (err) {
      setError("Invalid Student ID or Password");
    } finally {
      setLoading(false); // 無論成功或失敗都結束加載
    }
  };

  return (
    <div className={styles.loginPage}>
      <form onSubmit={handleSubmit} className={styles.form}>
        <h2>Login</h2>
        {error && <p className={styles.error}>{error}</p>}
        <input
          type="text"
          placeholder="Student ID"
          value={stuId}
          onChange={(e) => setStuId(e.target.value)}
          className={styles.input}
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className={styles.input}
        />
        <button type="submit" className={styles.button} disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </button>
      </form>
    </div>
  );
}

export default LoginPage;
