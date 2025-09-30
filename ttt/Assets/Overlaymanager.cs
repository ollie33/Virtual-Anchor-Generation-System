using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

public class OverlayManager : MonoBehaviour
{
    public AudioPlayer audioPlayer;   // 音訊控制
    public GameObject boxPrefab;      // UI Image (透明框框，預設 Inactive)

    private List<(float time, string region)> events = new List<(float, string)>();
    private Dictionary<string, RectTransform> regions = new Dictionary<string, RectTransform>();

    void Start()
    {
        LoadEvents("Assets/script/output3.txt");

        // 定義區域（UI Canvas座標）
        regions["top_right"] = CreateRegion(new Vector2(0.8f, 0.8f));
        regions["bottom_left"] = CreateRegion(new Vector2(0.2f, 0.2f));
        regions["center"] = CreateRegion(new Vector2(0.5f, 0.5f));

        // 一開始全部隱藏
        foreach (var r in regions.Values)
        {
            r.gameObject.SetActive(false);
        }

        StartCoroutine(PlayOverlay());
    }

    void LoadEvents(string path)
    {
        if (!File.Exists(path))
        {
            Debug.LogError("❌ 找不到事件檔案: " + path);
            return;
        }

        foreach (var line in File.ReadAllLines(path))
        {
            if (string.IsNullOrWhiteSpace(line)) continue;
            var parts = line.Split(',');
            if (parts.Length < 3) continue;

            if (float.TryParse(parts[0], out float time))
            {
                string region = parts[2].Trim();
                events.Add((time, region));
            }
        }
    }

    RectTransform CreateRegion(Vector2 anchorPos)
    {
        GameObject box = Instantiate(boxPrefab, transform);
        RectTransform rt = box.GetComponent<RectTransform>();

        rt.anchorMin = anchorPos;
        rt.anchorMax = anchorPos;
        rt.anchoredPosition = Vector2.zero;
        rt.sizeDelta = new Vector2(200, 100);

        // 預設隱藏
        box.SetActive(false);

        return rt;
    }

    IEnumerator PlayOverlay()
    {
        foreach (var e in events)
        {
            float waitTime = e.time - audioPlayer.GetCurrentTime();
            if (waitTime > 0)
                yield return new WaitForSeconds(waitTime);

            ShowBox(e.region);
        }
    }

    void ShowBox(string region)
    {
        if (regions.ContainsKey(region))
        {
            var box = regions[region].gameObject;
            StartCoroutine(FlashBox(box));
        }
    }

    IEnumerator FlashBox(GameObject box)
    {
        box.SetActive(true);
        yield return new WaitForSeconds(2f); // 顯示 2 秒
        box.SetActive(false);
    }
}
