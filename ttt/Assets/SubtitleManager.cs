using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using TMPro;
using System.IO;
using System.Text.RegularExpressions;
using UnityEngine.UI;

public class SubtitleManager : MonoBehaviour
{
    public TextMeshProUGUI subtitleText;
    public string scriptFilePath = "Assets/script/script.txt";
    public float charsPerSecond = 4.9f;

    private List<string> sentences = new List<string>();
    private int currentIndex = 0;
    private RectTransform backgroundRect;

    private LogoManager logoManager;

    void Awake()
    {
        TMP_FontAsset font = Resources.Load<TMP_FontAsset>("Fonts/GeneratedFont");
        if (font == null)
        {
            Debug.LogError("❌ 找不到 GeneratedFont 字型資產，請確認路徑 Resources/Fonts/GeneratedFont.asset");
        }
        else
        {
            subtitleText.font = font;
            Debug.Log("✅ 已套用自製字型 GeneratedFont");
        }
        SetupSubtitleBackground();
    }

    void Start()
    {
        logoManager = FindObjectOfType<LogoManager>();
        if (logoManager == null)
            Debug.LogWarning("⚠️ 找不到 LogoManager，Logo 不會顯示。");

        LoadScript();
        StartSubtitles();

        if (subtitleText != null)
        {
            subtitleText.color = new Color32(255, 255, 255, 255); // 最白的字體顏色
            subtitleText.fontStyle = FontStyles.Bold;             // 加粗字體
            subtitleText.fontSharedMaterial.DisableKeyword("OUTLINE_ON"); // 關閉黑邊

            subtitleText.fontSharedMaterial.SetFloat(ShaderUtilities.ID_OutlineWidth, 0f);
            subtitleText.fontSharedMaterial.SetColor(ShaderUtilities.ID_OutlineColor, Color.clear);

            RectTransform rect = subtitleText.GetComponent<RectTransform>();
            rect.sizeDelta = new Vector2(rect.sizeDelta.x + 600f, rect.sizeDelta.y);
        }
    }

    void SetupSubtitleBackground()
    {
        GameObject backgroundGO = new GameObject("SubtitleBackground");
        backgroundGO.transform.SetParent(subtitleText.transform.parent, false);

        Image bgImage = backgroundGO.AddComponent<Image>();
        bgImage.color = new Color(0, 0, 0, 0.4f); // 半透明黑底

        backgroundRect = backgroundGO.GetComponent<RectTransform>();
        RectTransform subtitleRect = subtitleText.GetComponent<RectTransform>();

        backgroundRect.anchorMin = subtitleRect.anchorMin;
        backgroundRect.anchorMax = subtitleRect.anchorMax;
        backgroundRect.pivot = subtitleRect.pivot;
        backgroundRect.anchoredPosition = subtitleRect.anchoredPosition + new Vector2(0, -10f);
        backgroundRect.sizeDelta = subtitleRect.sizeDelta;
        backgroundGO.transform.SetSiblingIndex(subtitleText.transform.GetSiblingIndex());
    }

    void Update()
    {
        if (backgroundRect != null && subtitleText != null)
        {
            float preferredWidth = subtitleText.preferredWidth;
            float preferredHeight = subtitleText.preferredHeight;
            float paddingX = 80f;
            float paddingY = 40f;
            backgroundRect.sizeDelta = new Vector2(preferredWidth + paddingX, preferredHeight + paddingY);
        }
    }

    public void StartSubtitles()
    {
        StopAllCoroutines();
        currentIndex = 0;
        StartCoroutine(PlaySubtitles());
    }

    void LoadScript()
    {
        if (!File.Exists(scriptFilePath))
        {
            Debug.LogError("❌ 找不到講稿檔：" + scriptFilePath);
            return;
        }

        string content = File.ReadAllText(scriptFilePath);
        if (content.Contains("以上就是今日關於"))
        {
            MarqueeManager mm = FindObjectOfType<MarqueeManager>();
            if (mm != null)
            {
                try
                {
                    mm.ShowMarquee("投資有風險，請理性投資");
                }
                catch (System.Exception e)
                {
                    Debug.LogError("❌ MarqueeManager 無法顯示跑馬燈: " + e.Message);
                }
            }
            else
            {
                Debug.LogWarning("⚠️ 找不到 MarqueeManager，無法顯示跑馬燈");
            }
        }

        string pattern = @"(?<=[。！？!?，,；;])";
        string[] split = Regex.Split(content, pattern);

        sentences.Clear();
        foreach (string s in split)
        {
            string trimmed = s.Trim();
            if (string.IsNullOrEmpty(trimmed))
            {
                sentences.Add("<EMPTY_LINE>");
            }
            else
            {
                if (System.Text.RegularExpressions.Regex.IsMatch(trimmed, @"^\*+$"))
                {
                    continue;
                }
                sentences.Add(trimmed);
            }
        }
    }

    IEnumerator PlaySubtitles()
    {
        AudioSource audioSource = FindObjectOfType<AudioSource>();
        float totalDuration = 30f;
        if (audioSource != null && audioSource.clip != null)
        {
            totalDuration = audioSource.clip.length;
        }
        else
        {
            Debug.LogWarning("⚠️ 找不到 AudioSource 或 clip，將使用預設 30 秒總長度");
        }

        // 計算總字數
        float totalChars = 0f;
        foreach (string s in sentences)
        {
            if (s != "<EMPTY_LINE>")
            {
                totalChars += s.Length;
            }
        }

        while (currentIndex < sentences.Count)
        {
            string sentence = sentences[currentIndex];

            ArrowManager am = FindObjectOfType<ArrowManager>();
            if (am != null)
            {
                am.CheckKeywordAndShowArrow(sentence);
            }

            // 每句字幕時呼叫LogoManager顯示對應logo
            if (logoManager != null && sentence != "<EMPTY_LINE>")
            {
                logoManager.CheckKeywordAndShowLogo(sentence);
            }

            if (sentence == "<EMPTY_LINE>")
            {
                subtitleText.text = "";
                currentIndex++;
                continue;
            }

            subtitleText.text = sentence;

            float duration = (sentence.Length / totalChars) * totalDuration;

            yield return new WaitForSeconds(duration);
            currentIndex++;
        }

        subtitleText.text = "";
    }

}
