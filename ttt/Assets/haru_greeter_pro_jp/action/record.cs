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

        // 錄影輸出路徑
        string timestamp = System.DateTime.Now.ToString("yyyyMMdd_HHmmss");
        videoRecorder.OutputFile = $"Assets/Recordings/video_{timestamp}";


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