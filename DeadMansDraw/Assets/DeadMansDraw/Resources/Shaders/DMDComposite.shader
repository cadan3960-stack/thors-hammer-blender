// Final frame: world * light * 2 + glow, then warm/cool grade, vignette and desaturation (duels, death).
Shader "DeadMansDraw/Composite"
{
    Properties { _MainTex ("World", 2D) = "black" {} _LightTex ("Light", 2D) = "gray" {} _GlowTex ("Glow", 2D) = "black" {} _Grade ("Grade: vignette, saturation, brightness, heat", Vector) = (0.35, 1, 1, 0) }
    SubShader
    {
        Tags { "Queue"="Background" }
        Cull Off ZWrite Off ZTest Always
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex, _LightTex, _GlowTex; float4 _Grade;
            struct f { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            f vert (appdata_base i) { f o; o.p = UnityObjectToClipPos(i.vertex); o.uv = i.texcoord.xy; return o; }
            fixed4 frag (f i) : SV_Target
            {
                float2 uv = i.uv;
                if (_Grade.w > 0) uv.x += sin(floor(uv.y * 720) * 0.175 + _Time.y * 4) * _Grade.w * saturate(0.55 - abs(uv.y - 0.35)) / 640.0;
                float3 c = tex2D(_MainTex, uv).rgb * tex2D(_LightTex, uv).rgb * 2 + tex2D(_GlowTex, uv).rgb;
                float l = dot(c, float3(0.3, 0.59, 0.11)); c = lerp(l.xxx, c, _Grade.y);
                float2 d = i.uv - 0.5; c *= 1 - _Grade.x * smoothstep(0.18, 0.62, dot(d, d) * 1.7);
                return fixed4(c * _Grade.z, 1);
            }
            ENDCG
        }
    }
}
