import React from "react";
import styles from "./Header.module.css";

function Header({ student, onLogout, currentPage, onPageChange }) {
  return (
    <header className={styles.header}>
      <div className={styles.headerLeft}>
        <button
          className={`${styles.tabButton} ${
            currentPage === "debugging" ? styles.active : ""
          }`}
          onClick={() => onPageChange("debugging")}
          aria-label="Switch to Debugging"
        >
          程式求救 (Coding Help)
        </button>
        <button
          className={`${styles.tabButton} ${
            currentPage === "recommendation" ? styles.active : ""
          }`}
          onClick={() => onPageChange("recommendation")}
          aria-label="Switch to Recommendation"
        >
          錯誤回顧 (Error Review)
        </button>
      </div>
      <div className={styles.headerRight}>
        {student ? (
          <span className={styles.studentInfo}>
            {student.name} ({student.stu_id})
          </span>
        ) : (
          <span className={styles.studentInfoPlaceholder}>Loading...</span>
        )}
        <button
          onClick={onLogout}
          className={styles.logoutButton}
          aria-label="Logout"
        >
          Logout
        </button>
      </div>
    </header>
  );
}

export default Header;
