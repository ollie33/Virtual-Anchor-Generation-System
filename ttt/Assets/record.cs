using UnityEngine;
using UnityEditor.Recorder;
using UnityEditor.Recorder.Input;
using System.Collections;
using System.Collections.Generic;

public class record : MonoBehaviour{
    public action action;
    private bool isRecording = false;
    private RecorderController recorderController;

    void Start() {
    action = GetComponent<action>();
    if (action != null) {
        action.enabled = true;
        action.OnDetectionFinished += StopRecording;
    }
    StartCoroutine(DelayedStartRecording());
}

IEnumerator DelayedStartRecording() {
    yield return null; // 等一幀，確保 action.Start() 先跑完
    StartRecording();
}




    // 開始錄影
    public void StartRecording() {
        if (isRecording) return;

        Debug.Log("開始錄影");
        isRecording = true;

        // 錄影設定
        var controllerSettings = ScriptableObject.CreateInstance<RecorderControllerSettings>();
        recorderController = new RecorderController(controllerSettings);

        var videoRecorder = ScriptableObject.CreateInstance<MovieRecorderSettings>();
        videoRecorder.name = "MyVideoRecorder";
        videoRecorder.Enabled = true;

        // 🔧 修改：錄影輸出路徑 - 從環境變數讀取檔名
        string filename;
        string envFilename = System.Environment.GetEnvironmentVariable("VIDEO_FILENAME");

        if (!string.IsNullOrEmpty(envFilename))
        {
            // 使用環境變數中的檔名
            filename = envFilename;
            Debug.Log($"📹 使用自訂檔名：{filename}");
        }
        else
        {
            // 如果環境變數不存在，使用預設的時間戳記命名
            string timestamp = System.DateTime.Now.ToString("yyyyMMdd_HHmmss");
            filename = $"video_{timestamp}";
            Debug.Log($"⚠️ 環境變數未設定，使用預設檔名：{filename}");
        }

        videoRecorder.OutputFile = $"Assets/Recordings/{filename}";
        Debug.Log($"✅ 錄影路徑：Assets/Recordings/{filename}.webm");


        // 錄影格式
        videoRecorder.OutputFormat = MovieRecorderSettings.VideoRecorderOutputFormat.WebM;
        //videoRecorder.VideoBitRateMode = VideoBitrateMode.High;

        // 螢幕錄影
        videoRecorder.ImageInputSettings = new GameViewInputSettings{
            OutputWidth = 1920,
            OutputHeight = 1080
        };

        controllerSettings.AddRecorderSettings(videoRecorder);
        controllerSettings.SetRecordModeToManual();
        controllerSettings.FrameRate = 30.0f;

        recorderController.PrepareRecording();

        // 🔧 修改：加入錄影開始的 Debug 訊息
        Debug.Log($"▶ 開始錄影：{videoRecorder.OutputFile}.webm");
        
        // 開始錄影
        recorderController.StartRecording();
//Debug.Log("0");
        // 啟用關鍵字分析
        if (action != null) {
//Debug.Log("1");
            action.enabled = true;
//Debug.Log("2");
            action.StartDetection();
            //isRecording = false;
//Debug.Log("3");
        }
    }

    // 停止錄影
    public void StopRecording() {
        if (!isRecording) return;

        Debug.Log("結束錄影");
        isRecording = false;

        recorderController.StopRecording();

        #if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
        #endif
    }
}