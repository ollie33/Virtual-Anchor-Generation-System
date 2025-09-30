using UnityEditor;
using UnityEngine;

[InitializeOnLoad]
public class PlayModeController
{
    static PlayModeController()
    {
        // 偵測 Play Mode 狀態變化
        EditorApplication.playModeStateChanged += OnPlayModeChanged;
    }

    public static void EnterPlayMode()
    {
        if (!EditorApplication.isPlaying)
        {
            EditorApplication.isPlaying = true;
            Debug.Log("▶ Unity 進入 Play Mode (from Python)");
        }
    }

    private static void OnPlayModeChanged(PlayModeStateChange state)
    {
        // 當 PlayMode 停止時，自動關閉 Unity
        if (state == PlayModeStateChange.EnteredEditMode)
        {
            Debug.Log("⏹ Play Mode 停止，關閉 Unity Editor");
            EditorApplication.Exit(0);  // 完全關閉 Unity
        }
    }
}
