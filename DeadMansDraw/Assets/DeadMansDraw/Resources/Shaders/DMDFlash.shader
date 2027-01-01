// Solid silhouette in the tint colour: hit flashes, poster shadows and the decoys of The Widow.
Shader "DeadMansDraw/Flash"
{
    Properties { _MainTex ("Texture", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Cull Off ZWrite Off ZTest Always Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            struct v { float4 p : POSITION; float2 uv : TEXCOORD0; fixed4 c : COLOR; };
            struct f { float4 p : SV_POSITION; float2 uv : TEXCOORD0; fixed4 c : COLOR; };
            f vert (v i) { f o; o.p = UnityObjectToClipPos(i.p); o.uv = i.uv; o.c = i.c; return o; }
            fixed4 frag (f i) : SV_Target { return fixed4(i.c.rgb, tex2D(_MainTex, i.uv).a * i.c.a); }
            ENDCG
        }
    }
}
