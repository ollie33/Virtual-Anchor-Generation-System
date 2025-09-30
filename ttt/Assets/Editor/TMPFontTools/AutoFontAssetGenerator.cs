#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using TMPro;
using System.IO;
using System.Collections.Generic;

public class AutoFontAssetGenerator
{
    [MenuItem("Tools/TMPFontTools/Generate TMP Font from Script")]
    public static void GenerateFontAsset()
    {
        string fontPath = "Assets/Fonts/SourceHanSansTC-VF"; // 確保這裡是 .otf/.ttf
        string scriptPath = "Assets/Audio/script.txt";
        string savePath = "Assets/Resources/Fonts/GeneratedFont.asset";

        Font sourceFont = AssetDatabase.LoadAssetAtPath<Font>(fontPath);
        if (sourceFont == null)
        {
            Debug.LogError("❌ 無法載入字體：" + fontPath);
            return;
        }

        string script = File.ReadAllText(scriptPath);
        HashSet<char> uniqueChars = new HashSet<char>(script);

        // 加入常用標點
        string extra = "。，、！？：；“”‘’（）《》【】—…";
        foreach (char c in extra)
            uniqueChars.Add(c);

        string characterList = new string(new List<char>(uniqueChars).ToArray());

        TMP_FontAsset fontAsset = TMP_FontAsset.CreateFontAsset(
            sourceFont,
            90, 9, UnityEngine.TextCore.LowLevel.GlyphRenderMode.SDFAA,
            1024, 1024, AtlasPopulationMode.Static, true);

        fontAsset.TryAddCharacters(characterList, out string missing);

        if (!string.IsNullOrEmpty(missing))
        {
            Debug.LogWarning("⚠️ 有缺字：" + missing);
        }

        AssetDatabase.CreateAsset(fontAsset, savePath);
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();

        Debug.Log("✅ 已建立字型並儲存於：" + savePath);
    }
}
#endif
