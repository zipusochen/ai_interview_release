from interview_core import InterviewEngine


def main():
    engine = InterviewEngine()
    print(f"成功连接数据库，当前共有 {engine.collection_count()} 条数据。")
    print("🤖 面试官：你好！准备好开始面试了吗？(输入 exit 退出)")

    session_payload = engine.start_session()
    session_id = session_payload["session"]["session_id"]
    print(f"🤖 面试官 [{session_payload['keyword']}]：{session_payload['question']}")

    while True:
        user_query = input("👤 你：").strip()
        if user_query.lower() in {"exit", "退出"}:
            end_payload = engine.end_session(session_id)
            if end_payload["final_report"]:
                print(f"\n{'=' * 10} 面试总结 {'=' * 10}")
                print(f"🎯 综合总分：{end_payload['final_report'].get('total_score', 'N/A')}")
                print(f"🌟 核心优势：{end_payload['final_report'].get('strengths', '暂无')}")
                print(f"📚 学习建议：{end_payload['final_report'].get('path', '暂无')}")
                print(f"{'=' * 30}")
            else:
                print("未进行有效面试，记录未保存。")
            break

        payload = engine.submit_answer(session_id, user_query)
        if payload["status"] == "switched":
            if payload["report"]:
                print(f"✅ 当前题评分：{payload['report'].get('score_total', 'N/A')}")
            print(f"🤖 面试官 [{payload['keyword']}]：{payload['question']}")
            continue

        print("🤖 面试官：", payload["reply"])
        if payload["question_complete"]:
            print("\n系统提示：本题探讨结束，自动切换新题目...\n")
            next_payload = engine.next_question(session_id)
            if next_payload["report"]:
                print(f"✅ 当前题评分：{next_payload['report'].get('score_total', 'N/A')}")
            print(f"🤖 面试官 [{next_payload['keyword']}]：{next_payload['question']}")


if __name__ == "__main__":
    main()
