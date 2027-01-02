// The screens as they really are, without Unreal: whatever the game's painter hands to Slate goes onto a tape, and a web page draws the tape again on a canvas.
// harness/trip_screens.py makes pictures of it. It isn't Slate, so a blur, a soft edge or the gap between two letters can look a little different.
#include "Engine.h"
#include <algorithm>
#include <cstdarg>

namespace
{
	std::string Say(const char* F, ...) { char B[700]; va_list A; va_start(A, F); std::vsnprintf(B, sizeof B, F, A); va_end(A); return B; }
	std::string Turn(const FSlateRenderTransform& T) { return Say("[%.5f,%.5f,%.5f,%.5f,%.2f,%.2f]", T.A_, T.B_, T.C_, T.D_, T.T_.X, T.T_.Y); }
	std::string Css(const FLinearColor& C) { const FColor K = C.ToFColor(true); return Say("\"rgba(%d,%d,%d,%.3f)\"", K.R, K.G, K.B, FMath::Clamp(C.A, 0.f, 1.f)); }
	std::string Quote(const FString& S) { std::string Out = "\""; for (const char C : ToUtf8(*S)) { if (C == '"' || C == '\\') Out += '\\'; if (C == '<') Out += "\\u003c"; else Out += C == '\n' ? ' ' : C; } return Out + "\""; }
	int32 FaceOf(const FSlateFontInfo& F) { const FString N = F.CompositeFont ? F.CompositeFont->File_ : FString(); return N.Contains(TEXT("Bowlby")) ? 0 : N.Contains(TEXT("ExtraBold")) ? 2 : N.Contains(TEXT("Black")) ? 3 : 1; }
	float PxOf(const FSlateFontInfo& F) { return F.Size / .75f; }
}

FVector2f FSlateTape::Size(const FString& S, const FSlateFontInfo& F)
{
	const int32 Face = FaceOf(F); float W = 0.f;
	for (int32 i = 0; i < S.Len(); ++i) { const int32 C = S[i]; W += C == 0x2212 ? Wide[Face][int('+')] : Wide[Face][C < 256 ? C : int('n')]; }
	return FVector2f((W + F.LetterSpacing * .001f * S.Len()) * PxOf(F), (Up[Face] + Down[Face]) * PxOf(F));
}

void FSlateTape::Box(uint32 L, const FPaintGeometry& G, const FSlateBrush* B, const FLinearColor& C)
{
	if (B && B->DrawAs == ESlateBrushDrawType::NoDrawType) return;
	const FLinearColor Tint = B ? C * B->TintColor.GetSpecifiedColor() : C;
	if (B && B->Object_) Items.push_back({ int32(L), "P(" + Quote(B->Object_->GetName().ToLower()) + "," + Turn(G.R_) + Say(",%.2f,%.2f,%.5f,%.5f,%.5f,%.5f,%.1f,", G.S_.X, G.S_.Y, B->Uv_.Min.X, B->Uv_.Min.Y, B->Uv_.Max.X, B->Uv_.Max.Y, B->Tiling == ESlateBrushTileType::Horizontal ? B->ImageSize.X : 0.f) + Css(Tint) + ")" });
	else Items.push_back({ int32(L), "F(" + Turn(G.R_) + Say(",%.2f,%.2f,%.2f,", G.S_.X, G.S_.Y, B ? B->Round_ : 0.f) + Css(Tint) + ")" });
}

void FSlateTape::Text(uint32 L, const FPaintGeometry& G, const FString& S, const FSlateFontInfo& F, const FLinearColor& C)
{
	const int32 Face = FaceOf(F); const float Px = PxOf(F);
	Items.push_back({ int32(L), "T(" + Quote(S) + "," + Turn(G.R_) + Say(",%d,%.2f,%.2f,%.2f,%d,", Face, Px, Up[Face] * Px, F.LetterSpacing * .001f * Px, F.OutlineSettings.OutlineSize) + Css(C) + "," + Css(F.OutlineSettings.OutlineColor) + ")" });
}

void FSlateTape::Lines(uint32 L, const FPaintGeometry& G, const TArray<FVector2f>& P, const FLinearColor& C, float Thick)
{
	std::string S = "L([";
	for (const FVector2f& A : P) { const FVector2f B = G.R_.TransformPoint(A); S += Say(S.size() > 3 ? ",%.1f,%.1f" : "%.1f,%.1f", B.X, B.Y); }
	Items.push_back({ int32(L), S + Say("],%.2f,", Thick) + Css(C) + ")" });
}

void FSlateTape::Corners(uint32 L, const TArray<FSlateVertex>& V, const TArray<uint32>& I)
{
	// Neighbours of one colour go out as one shape, so no seams show between them. Where the colour changes, it runs from the strongest corner to the opposite side.
	std::string One, Many; FColor Last(0, 0, 0, 0); bool bAny = false;
	const auto Css8 = [](const FColor& C, float A) { return Say("\"rgba(%d,%d,%d,%.3f)\"", C.R, C.G, C.B, A); };
	const auto Flush = [&] { if (bAny) One.pop_back(), Many += "S([" + One + "]," + Css8(Last, Last.A / 255.f) + ");\n"; One.clear(); bAny = false; };
	for (int32 k = 0; k + 2 < I.Num(); k += 3)
	{
		const FSlateVertex* T[3] = { &V[I[k]], &V[I[k + 1]], &V[I[k + 2]] };
		const std::string P = Say("%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,", T[0]->Position_.X, T[0]->Position_.Y, T[1]->Position_.X, T[1]->Position_.Y, T[2]->Position_.X, T[2]->Position_.Y);
		if (T[0]->Color == T[1]->Color && T[1]->Color == T[2]->Color) { if (bAny && !(Last == T[0]->Color)) Flush(); Last = T[0]->Color; One += P; bAny = true; continue; }
		Flush();
		std::sort(T, T + 3, [](const FSlateVertex* A, const FSlateVertex* B) { return A->Color.A > B->Color.A; });
		// Two strong corners: from their side to the third corner. One: from it to the other side.
		const bool bTwo = T[1]->Color.A - T[2]->Color.A > T[0]->Color.A - T[1]->Color.A; const FVector2f Lone = bTwo ? T[2]->Position_ : T[0]->Position_, A = bTwo ? T[0]->Position_ : T[1]->Position_, B = bTwo ? T[1]->Position_ : T[2]->Position_;
		const FVector2f Side = B - A; const float N = Side.X * Side.X + Side.Y * Side.Y; const FVector2f Foot = N > .001f ? A + Side * (((Lone.X - A.X) * Side.X + (Lone.Y - A.Y) * Side.Y) / N) : A; const FVector2f From = bTwo ? Foot : Lone, To = bTwo ? Lone : Foot;
		Many += "G([" + P.substr(0, P.size() - 1) + Say("],%.1f,%.1f,%.1f,%.1f,", From.X, From.Y, To.X, To.Y) + Css8(T[0]->Color, T[0]->Color.A / 255.f) + "," + Css8(T[2]->Color, T[2]->Color.A / 255.f) + ");\n";
	}
	Flush(); Items.push_back({ int32(L), Many });
}

void FSlateTape::Blur(uint32 L, const FPaintGeometry&, float Strength) { Items.push_back({ int32(L), Say("B(%.1f)", Strength) }); }

std::vector<FSlateTape::FItem> FSlateTape::InOrder() const { std::vector<FItem> All = Items; std::stable_sort(All.begin(), All.end(), [](const FItem& A, const FItem& B) { return A.Layer < B.Layer; }); return All; }

std::string FSlateTape::Page(const std::string& Behind, int Wide) const
{
	const std::vector<FItem> All = InOrder();
	std::string Out = "<canvas id=c width=" + std::to_string(Wide) + " height=1080></canvas><script>const Files={";
	std::map<std::string, bool> Used; for (const FItem& I : All) if (I.Js[0] == 'P') Used[I.Js.substr(3, I.Js.find('"', 3) - 3)] = true;
	for (const auto& [Name, b] : Used) if (const auto Is = Pictures.find(Name); Is != Pictures.end()) Out += "\"" + Name + "\":\"" + Is->second.File + "\",";
	if (!Behind.empty()) Out += "\"\":\"" + Behind + "\"";
	Out += R"JS(},I={},c=document.getElementById('c'),x=c.getContext('2d'),Face=['Sign','Bold','ExtraBold','Black'];
const Way=m=>x.setTransform(...m);
function C(m,w,h,f){x.save();Way(m);x.beginPath();x.rect(0,0,w,h);x.clip();f();x.restore()}
function F(m,w,h,r,k){Way(m);x.fillStyle=k;x.beginPath();x.roundRect(0,0,w,h,Math.min(r,w/2,h/2));x.fill()}
const Dyed={};function Dye(n,k){const i=I[n],p=k.match(/[\d.]+/g).map(Number);if(p[0]>250&&p[1]>250&&p[2]>250)return[i,p[3]];const id=n+p.slice(0,3);if(!Dyed[id]){const d=Object.assign(document.createElement('canvas'),{width:i.width,height:i.height}),y=d.getContext('2d');y.drawImage(i,0,0);y.globalCompositeOperation='multiply';y.fillStyle=`rgb(${p.slice(0,3)})`;y.fillRect(0,0,d.width,d.height);y.globalCompositeOperation='destination-in';y.drawImage(i,0,0);Dyed[id]=d}return[Dyed[id],p[3]]}
function P(n,m,w,h,u,v,U,V,tile,k){if(!I[n])return;const[i,a]=Dye(n,k),X=i.width,Y=i.height;Way(m);x.globalAlpha=a;const put=(at,wide)=>x.drawImage(i,u*X,v*Y,(U-u)*X*wide/(tile||w),(V-v)*Y,at,0,wide+(U<1?.7:0),h+(V<1?.7:0));if(tile)for(let at=0;at<w;at+=tile)put(at,Math.min(tile,w-at));else put(0,w);x.globalAlpha=1}
function T(s,m,f,px,up,gap,o,k,ok){Way(m);x.font=`${px}px ${Face[f]}`;x.letterSpacing=gap+'px';x.textBaseline='alphabetic';if(o){x.lineJoin='round';x.lineWidth=o*2;x.strokeStyle=ok;x.strokeText(s,0,up)}x.fillStyle=k;x.fillText(s,0,up)}
function L(p,w,k){x.resetTransform();x.strokeStyle=k;x.lineWidth=w;x.lineJoin='round';x.lineCap='butt';x.beginPath();for(let i=0;i<p.length;i+=2)x[i?'lineTo':'moveTo'](p[i],p[i+1]);if(p.length>4&&Math.hypot(p[0]-p.at(-2),p[1]-p.at(-1))<.5)x.closePath();x.stroke()}
const Tri=p=>{x.beginPath();for(let i=0;i<p.length;i+=6){let q=p.slice(i,i+6);if((q[2]-q[0])*(q[5]-q[1])-(q[4]-q[0])*(q[3]-q[1])<0)q=[q[0],q[1],q[4],q[5],q[2],q[3]];x.moveTo(q[0],q[1]);x.lineTo(q[2],q[3]);x.lineTo(q[4],q[5]);x.closePath()}x.fill()};
function S(p,k){x.resetTransform();x.fillStyle=k;Tri(p)}
function G(p,a,b,d,e,k,l){x.resetTransform();const g=x.createLinearGradient(a,b,d,e);g.addColorStop(0,k);g.addColorStop(1,l);x.fillStyle=g;Tri(p)}
function B(s){const d=Object.assign(document.createElement('canvas'),{width:c.width,height:1080});d.getContext('2d').drawImage(c,0,0);x.resetTransform();x.filter=`blur(${s}px)`;x.drawImage(d,0,0);x.filter='none'}
async function Draw(){await Promise.all(Face.map(f=>document.fonts.load('20px '+f)));await Promise.all(Object.entries(Files).map(([n,f])=>new Promise(go=>{const i=new Image;i.onload=()=>{I[n]=i;go()};i.onerror=go;i.src=f})));
if(I['']){const i=I[''],k=Math.max(c.width/i.width,1080/i.height);x.drawImage(i,(c.width-i.width*k)/2,(1080-i.height*k)/2,i.width*k,i.height*k)}else F([1,0,0,1,0,0],c.width,1080,0,'#7fb3a6');
)JS";
	for (const FItem& I : All) Out += (I.Clip.empty() ? I.Js : I.Clip + (I.Js.find('\n') == std::string::npos ? I.Js : "{" + I.Js + "}") + ")") + ";\n";
	return Out + "}window.Done=Draw()</script>";
}
