import React from "react";
import styles from "./ErrorStats.module.css";

function ErrorStats({ errors }) {
  if (!errors || errors.length === 0) {
    return <p className={styles.noData}>目前無錯誤統計資料。</p>;
  }

  return (
    <div className={styles.errorStats}>
      <h3>錯誤統計</h3>
      <table className={styles.errorTable}>
        <thead>
          <tr>
            <th>錯誤類型</th>
            <th>次數</th>
          </tr>
        </thead>
        <tbody>
          {errors.map((error, index) => (
            <tr key={index}>
            <td>{error.type}</td>
            <td>{error.count}</td>
          </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default ErrorStats;
