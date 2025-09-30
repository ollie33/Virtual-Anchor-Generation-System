using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using System.Collections;

public class ScriptParser : MonoBehaviour
{
    public string inputFilePath = "Assets/script/script.txt";
    public string outputFilePath = "Assets/script/output.txt";
    public float wordsPerSecond = 4.8f;

    public IEnumerator ParseScriptCoroutine()
    {
        ParseScript();
        yield return null;
    }

    void ParseScript()
    {
        try
        {
            if (!File.Exists(inputFilePath))
            {
                Debug.LogError("找不到 script.txt 文件！");
                return;
            }

            string text = File.ReadAllText(inputFilePath);
            string[] paragraphs = text.Split(new string[] { "\n\n", "\r\n\r\n" }, StringSplitOptions.RemoveEmptyEntries);
            List<string> outputLines = new List<string>();

            int currentTime = 0;
            for (int i = 0; i < paragraphs.Length; i++)
            {
                string paragraph = paragraphs[i].Trim();
                if (!string.IsNullOrEmpty(paragraph))
                {
                    int duration = Mathf.RoundToInt(paragraph.Length / wordsPerSecond);
                    string backgroundImage = $"{i + 1}.jpg";
                    outputLines.Add($"{currentTime}|第{i + 1}段|{backgroundImage}");
                    currentTime += duration;
                }
            }

            File.WriteAllLines(outputFilePath, outputLines);
            Debug.Log("✅ 解析完成，輸出文件：" + outputFilePath);
        }
        catch (Exception e)
        {
            Debug.LogError("解析時發生錯誤：" + e.Message);
        }
    }
}
