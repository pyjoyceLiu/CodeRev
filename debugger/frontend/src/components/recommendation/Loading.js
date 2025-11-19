import React from "react";
import styles from "./Loading.module.css";

function Loading() {
  return (
    <div className={styles.loadingContainer}>
      <div className={styles.spinner}></div>
      <p>補救教材加載中，請稍候...</p>
    </div>
  );
}

export default Loading;
