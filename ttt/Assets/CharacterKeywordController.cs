using System.Collections.Generic;
using System.IO;
using UnityEngine;

public class CharacterKeywordController : MonoBehaviour
{
    [Header("角色設定")]
    public GameObject character;

    [Header("講稿檔案設定")]
    public string inputFilePath = "Assets/script/script.txt";

    [Header("關鍵字（移動觸發）")]
    public string[] specialSentences = { "觀眾朋友", "首先", "大家好", "各位觀眾" };

    private class KeywordCommand
    {
        public int time;
        public string keyword;
        public Vector3 position;
    }

    private List<KeywordCommand> commands = new List<KeywordCommand>();
    private float timer = 0f;
    private int currentIndex = 0;

    // 原始設定位置
    private Vector3 originalPosition = new Vector3(7f, -2.8f, 0f);

    void Start()
    {
        GenerateKeywordTimestamps();
    }

    void Update()
    {
        if (commands.Count == 0) return;

        timer += Time.deltaTime;

        if (currentIndex < commands.Count && timer >= commands[currentIndex].time)
        {
            var cmd = commands[currentIndex];

            if (cmd.keyword == "*")
            {
                // 遇到 * 回到原始設定位置
                character.transform.position = originalPosition;
                Debug.Log($"[{cmd.time}s] 遇到 * → 回到原始位置 {originalPosition}");
            }
            else
            {
                // 一般關鍵字移動
                character.transform.position = cmd.position;
                Debug.Log($"[{cmd.time}s] 執行關鍵字指令：{cmd.keyword} → {cmd.position}");
            }

            currentIndex++;
        }
    }

    private void GenerateKeywordTimestamps()
    {
        if (!File.Exists(inputFilePath))
        {
            Debug.LogError("找不到講稿檔案：" + inputFilePath);
            return;
        }

        string text = File.ReadAllText(inputFilePath);

        // 處理特殊關鍵字
        foreach (string keyword in specialSentences)
        {
            int index = text.IndexOf(keyword);
            if (index != -1)
            {
                int end = index + keyword.Length;
                int second = Mathf.FloorToInt(end / 4.6f);

                Vector3 pos = new Vector3(7f, -2.8f, 0f);
                commands.Add(new KeywordCommand { time = second, keyword = keyword, position = pos });

                Debug.Log($"✅ 找到關鍵字：{keyword} (時間點: {second} 秒)");
            }
        }

        // 處理 *，當作特殊停頓點
        int starIndex = text.IndexOf("*");
        while (starIndex != -1)
        {
            int second = Mathf.FloorToInt(starIndex / 4.6f);

            commands.Add(new KeywordCommand { time = second, keyword = "*", position = originalPosition });
            Debug.Log($"✅ 找到 * (時間點: {second} 秒)");

            starIndex = text.IndexOf("*", starIndex + 1);
        }
    }
}
