using System.Collections;
using System.IO;
using UnityEngine;

public class GameManager : MonoBehaviour
{
    public BackgroundManager backgroundManager;
    public AudioPlayer audioPlayer;
    public CharacterKeywordController characterKeywordController;

    private string backgroundsPath = "Assets/backgrounds/";
    private string scriptPath = "Assets/script/script.txt"; // 這個路徑你要不要保留，看之後還會不會用到講稿
    private string audioPath = "Assets/audio/audio.wav";

    private bool hasStarted = false;

    void Start()
    {
        StartCoroutine(CheckAndRun());
    }

    IEnumerator CheckAndRun()
    {
        Debug.Log("🔍 檢查必要檔案是否齊全...");
        while (!hasStarted)
        {
            if (AllFilesExist())
            {
                hasStarted = true;
                Debug.Log("✅ 所有檔案已就緒，開始執行主流程！");
                yield return StartCoroutine(RunSequence());
            }
            else
            {
                Debug.Log("⚠️ 檔案尚未齊全，等待中...");
                yield return new WaitForSeconds(2f); // 每 2 秒檢查一次
            }
        }
    }

    bool AllFilesExist()
    {
        bool hasScript = File.Exists(scriptPath); // 如果之後 script 不一定要檢查，可以移掉
        bool hasAudio = File.Exists(audioPath);
        bool hasImages = Directory.Exists(backgroundsPath) && Directory.GetFiles(backgroundsPath, "*.jpg").Length > 0;
        return hasScript && hasAudio && hasImages;
    }

    IEnumerator RunSequence()
    {
        Debug.Log("🎭 啟動角色控制器...");
        if (characterKeywordController != null)
        {
            Debug.Log("✅ CharacterKeywordController 已啟動。");
        }
        else
        {
            Debug.LogWarning("⚠️ 沒有設定 CharacterKeywordController，角色將不會移動。");
        }

        yield return new WaitForSeconds(0.5f);
        // 如果你保留 StartBackgroundChange()：
        if (backgroundManager != null)
        {
            backgroundManager.StartBackgroundChange();
        }
        
        audioPlayer.PlayAudio();

        Debug.Log("🎬 播放與錄影流程已啟動。");
        yield break;
    }
}
