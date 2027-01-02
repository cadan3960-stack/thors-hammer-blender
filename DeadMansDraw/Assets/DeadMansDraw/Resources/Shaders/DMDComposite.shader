// Final frame. Cuts the visible part out of the buffers and enlarges it with clean pixel edges, then world * light * 2 + glow, bloom, colour mood, vignette and desaturation (duels, death).
Shader "DeadMansDraw/Composite"
{
    Properties { _MainTex ("World", 2D) = "black" {} _LightTex ("Light", 2D) = "gray" {} _GlowTex ("Glow", 2D) = "black" {} _Grade ("Vignette, saturation, brightness, heat", Vector) = (0.35, 1, 1, 0) _View ("Cut: size, corner", Vector) = (1, 1, 0, 0) _Buf ("Buffer size, enlargement, bloom", Vector) = (1024, 584, 1, 0.5) _Low ("Shadow colour, amount", Vector) = (0.1, 0.03, 0.16, 0.3) _High ("Light colour", Vector) = (1, 1, 1, 1) }
    SubShader
    {
        Tags { "Queue"="Background" }
        Cull Off ZWrite Off ZTest Always
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"
            sampler2D _MainTex, _LightTex, _GlowTex; float4 _Grade, _View, _Buf, _Low, _High;
            struct f { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            f vert (appdata_base i) { f o; o.p = UnityObjectToClipPos(i.vertex); o.uv = i.texcoord.xy; return o; }
            float3 soft (float2 u, float l) { float4 q = float4(u, 0, l); return tex2Dlod(_MainTex, q).rgb * tex2Dlod(_LightTex, float4(u, 0, 0)).rgb * 2 + tex2Dlod(_GlowTex, q).rgb; }
            fixed4 frag (f i) : SV_Target
            {
                float2 u = _View.zw + i.uv * _View.xy;
                if (_Grade.w > 0) u.x += sin(floor(u.y * _Buf.y) * 0.175 + _Time.y * 4) * _Grade.w * saturate(0.55 - abs(i.uv.y - 0.35)) / _Buf.x;
                float2 p = u * _Buf.xy, r = frac(p) - 0.5; float k = 0.5 - 0.5 / _Buf.z; float2 s = (floor(p) + 0.5 + (r - clamp(r, -k, k)) * _Buf.z) / _Buf.xy;
                float3 c = tex2Dlod(_MainTex, float4(s, 0, 0)).rgb * tex2Dlod(_LightTex, float4(u, 0, 0)).rgb * 2 + tex2Dlod(_GlowTex, float4(s, 0, 0)).rgb;
                float3 b = (soft(u, 2.5) + soft(u, 4.5)) * 0.5; c += max(b - 0.46, 0) * _Buf.w;
                float l = dot(c, float3(0.3, 0.59, 0.11)); c = lerp(c, c * _High.rgb, saturate(l * 1.4)) + _Low.rgb * _Low.a * (1 - smoothstep(0.0, 0.5, l)); c = lerp(l.xxx, c, _Grade.y);
                float2 d = i.uv - 0.5; c *= 1 - _Grade.x * smoothstep(0.16, 0.62, dot(d, d) * 1.7);
                return fixed4(c * _Grade.z, 1);
            }
            ENDCG
        }
    }
}
