import React from "react";
import styles from "./Sidebar.module.css";

function RecommendationSidebar({ selectedWeek, onSelectWeek }) {
  // 定義可用的週次（根據後端數據或固定範圍）
  const weeks = Array.from({ length: 7 }, (_, i) => i + 1);

  return (
    <div className={styles.sidebar}>
      <h3 className={styles.title}>選擇週次</h3>
      <ul className={styles.weekList}>
        {weeks.map((week) => (
          <li
            key={week}
            className={`${styles.weekItem} ${
              week === selectedWeek ? styles.active : ""
            }`}
            onClick={() => onSelectWeek(week)}
          >
            第 {week} 週
          </li>
        ))}
      </ul>
    </div>
  );
}

export default RecommendationSidebar;
