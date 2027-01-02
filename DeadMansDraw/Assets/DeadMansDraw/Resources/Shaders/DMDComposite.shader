// Final frame. Cuts the visible part out of the buffers and enlarges it with clean pixel edges, then world * light * 2 + glow, bloom, colour mood, vignette and desaturation (duels, death).
Shader "DeadMansDraw/Composite"
{
    Properties { _MainTex ("World", 2D) = "black" {} _LightTex ("Light", 2D) = "gray" {} _GlowTex ("Glow", 2D) = "black" {} _Grade ("Vignette, saturation, brightness, heat", Vector) = (0.35, 1, 1, 0) _View ("Cut: size, corner", Vector) = (1, 1, 0, 0) _Buf ("Buffer size, enlargement, bloom", Vector) = (1024, 584, 1, 0.5) _Low ("Shadow colour, amount", Vector) = (0.1, 0.03, 0.16, 0.3) _High ("Light colour", Vector) = (1, 1, 1, 1) _Fx ("Sun on screen, strength of its rays, the Sight", Vector) = (0.5, 1.2, 0, 0) }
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
            sampler2D _MainTex, _LightTex, _GlowTex; float4 _Grade, _View, _Buf, _Low, _High, _Fx;
            struct f { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            f vert (appdata_base i) { f o; o.p = UnityObjectToClipPos(i.vertex); o.uv = i.texcoord.xy; return o; }
            float3 soft (float2 u, float l) { float4 q = float4(u, 0, l); return tex2Dlod(_MainTex, q).rgb * tex2Dlod(_LightTex, float4(u, 0, 0)).rgb * 2 + tex2Dlod(_GlowTex, q).rgb; }
            fixed4 frag (f i) : SV_Target
            {
                float2 u = _View.zw + i.uv * _View.xy;
                if (_Grade.w > 0) u.x += sin(floor(u.y * _Buf.y) * 0.175 + _Time.y * 4) * _Grade.w * saturate(0.55 - abs(i.uv.y - 0.35)) / _Buf.x;
                float2 p = u * _Buf.xy, r = frac(p) - 0.5; float k = 0.5 - 0.5 / _Buf.z; float2 s = (floor(p) + 0.5 + (r - clamp(r, -k, k)) * _Buf.z) / _Buf.xy;
                float3 c = tex2Dlod(_MainTex, float4(s, 0, 0)).rgb * tex2Dlod(_LightTex, float4(u, 0, 0)).rgb * 2 + tex2Dlod(_GlowTex, float4(s, 0, 0)).rgb;
                float3 b = (soft(u, 2.5) + soft(u, 4.5)) * 0.5; c += max(b - 0.42, 0) * _Buf.w;
                if (_Fx.z > 0) { float2 q = (_View.zw + _Fx.xy * _View.xy - u) / 9; float3 a = 0, lit = tex2Dlod(_LightTex, float4(u, 0, 0)).rgb * 2; for (int n = 1; n < 9; n++) a += max(tex2Dlod(_MainTex, float4(u + q * n, 0, 3)).rgb * lit - 0.8, 0) * (1 - n * 0.06); c += a * _Fx.z * 0.125 * _High.rgb; }
                float l = dot(c, float3(0.3, 0.59, 0.11)); c = lerp(c, c * _High.rgb, saturate(l * 1.4)) + _Low.rgb * _Low.a * (1 - smoothstep(0.0, 0.5, l));
                c = saturate(c); c = lerp(c, c * c * (3 - 2 * c), 0.42); l = dot(c, float3(0.3, 0.59, 0.11)); float m = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b)); c = lerp(l.xxx, c, _Grade.y * (1.12 - 0.24 * m));
                float2 d = i.uv - 0.5; float e = dot(d, d) * 1.7;
                if (_Fx.w > 0) { float3 w = lerp(float3(0.10, 0.02, 0.05), float3(1.25, 0.72, 0.34), smoothstep(0.02, 0.9, l)); float keep = saturate(c.r * 1.6 - c.g - c.b * 0.6) * 0.8; c = lerp(c, lerp(w, c * float3(1.3, 0.9, 0.7), keep), _Fx.w * 0.82) * (1 - _Fx.w * smoothstep(0.12, 0.6, e) * 0.75); }
                c *= 1 - _Grade.x * smoothstep(0.16, 0.62, e);
                return fixed4(c * _Grade.z, 1);
            }
            ENDCG
        }
    }
}
