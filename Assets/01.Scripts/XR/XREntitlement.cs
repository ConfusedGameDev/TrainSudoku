using UnityEngine;
#if UNITY_ANDROID && !UNITY_EDITOR && !DEVELOPMENT_BUILD
using Oculus.Platform;
using Oculus.Platform.Models;
#endif

namespace TrainSudoku.XR
{
    /// <summary>
    /// The Horizon Store entitlement check (Quest Store Release, M5): on launch, ask Meta's Platform SDK whether the
    /// signed-in user owns Tsugi, and quit if not. The store's VRC requires it within ten seconds of launch.
    /// </summary>
    /// <remarks>
    /// Runs only in a <b>release build on the headset</b>. The Editor has no Meta user to ask, and a development build
    /// is sideloaded and would always be refused. A release APK sideloaded outside the store is refused too
    /// (<c>Entitlement for packageName=... not found</c>), so test a release build through the Alpha channel.
    ///
    /// Only <c>com.meta.xr.sdk.platform</c> is installed, never Meta XR Core (XR-PRD X12). The SDK creates its own
    /// <c>CallbackRunner</c> once initialised, which is what delivers the two callbacks below.
    /// </remarks>
    static class XREntitlement
    {
        /// <summary>The Horizon Store app id for Tsugi XR. Public, not a secret: it is in every store URL.</summary>
        public const string AppId = "1504316092761474";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Check()
        {
#if UNITY_ANDROID && !UNITY_EDITOR && !DEVELOPMENT_BUILD
            try
            {
                // Qualified: inside TrainSudoku.XR, a bare `Core` is the TrainSudoku.Core namespace.
                Oculus.Platform.Core.AsyncInitialize(AppId).OnComplete(Initialised);
            }
            catch (UnityException e)
            {
                Refuse($"platform init threw: {e.Message}");
            }
#endif
        }

#if UNITY_ANDROID && !UNITY_EDITOR && !DEVELOPMENT_BUILD
        static void Initialised(Message<PlatformInitialize> message)
        {
            if (message.IsError || message.Data?.Result != PlatformInitializeResult.Success)
            {
                Refuse($"platform init failed: {message.GetError()?.Message}");
                return;
            }

            try
            {
                Entitlements.IsUserEntitledToApplication().OnComplete(Entitled);
            }
            catch (System.Exception e)
            {
                Refuse($"entitlement request threw: {e.Message}");
            }
        }

        static void Entitled(Message message)
        {
            if (message.IsError) Refuse($"not entitled: {message.GetError()?.Message}");
            else Debug.Log("[XR] Entitlement check passed.");
        }

        static void Refuse(string reason)
        {
            Debug.LogError($"[XR] Entitlement check failed ({reason}). Quitting.");
            UnityEngine.Application.Quit();
        }
#endif
    }
}
