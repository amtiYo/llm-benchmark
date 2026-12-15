// Vector art for the macOS icon. Quartz coordinates, 1024-unit canvas.
#include <CoreGraphics/CoreGraphics.h>
#include <ImageIO/ImageIO.h>
#include <cmath>
#include <cstring>
#include <cstdio>
#include <initializer_list>

static void icon(int pixels,const char* path){
    auto rgb=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    auto c=CGBitmapContextCreate(nullptr,pixels,pixels,8,4*pixels,rgb,kCGImageAlphaPremultipliedLast);
    CGContextScaleCTM(c,pixels/1024.,pixels/1024.);
    auto hue=[&](unsigned col,float alpha=1.){
        double r=(col>>16)/255.,g=((col>>8)&255)/255.,b=(col&255)/255.;
        CGContextSetRGBFillColor(c,r,g,b,alpha);CGContextSetRGBStrokeColor(c,r,g,b,alpha);
    };
    auto square=CGPathCreateWithRoundedRect(CGRectMake(100,100,824,824),184,184,nullptr);
    auto line=[&](double x,double y,double X,double Y,double width){
        CGContextMoveToPoint(c,x,y);CGContextAddLineToPoint(c,X,Y);
        CGContextSetLineWidth(c,width);CGContextStrokePath(c);
    };
    auto face=[&](std::initializer_list<CGPoint> pts){
        bool first=true;
        for(auto p:pts){
            if(first)CGContextMoveToPoint(c,p.x,p.y);else CGContextAddLineToPoint(c,p.x,p.y);
            first=false;
        }
        CGContextClosePath(c);CGContextFillPath(c);
    };
    CGContextSaveGState(c);CGContextSetShadow(c,CGSizeMake(0,-12),23);
    hue(0x07121d);CGContextAddPath(c,square);CGContextFillPath(c);CGContextRestoreGState(c);
    CGContextAddPath(c,square);CGContextClip(c);
    const CGFloat stops[]={.026,.080,.120,1.,.04,.168,.218,1.,.125,.36,.404,1.};
    auto gradient=CGGradientCreateWithColorComponents(rgb,stops,nullptr,3);
    CGContextDrawLinearGradient(c,gradient,{325,115},{680,914},kCGGradientDrawsBeforeStartLocation|kCGGradientDrawsAfterEndLocation);
    CGGradientRelease(gradient);
    if(pixels>32){
        hue(0x52d5c7,.21);
        for(int j=0;j<20;j++){
            for(int i=0;i<136;i++){
                double x=i*8.,y=806.-34*j+.21*x+52.*sin(x*.012+j*.21)+22.*cos(x*.027+j*.55);
                if(!i)CGContextMoveToPoint(c,x,y);else CGContextAddLineToPoint(c,x,y);
            }
            CGContextSetLineWidth(c,1.8);CGContextStrokePath(c);
        }
    }
    CGContextTranslateCTM(c,512,512);
    for(int j=0;j<4;j++){
        CGContextRotateCTM(c,M_PI*.5);hue(0x70e2d4);
        line(0,292,0,349,12);
        if(pixels>=128)for(int k=1;k<15;k++){
            double a=M_PI*k/30;
            double s=k%5==0?349:338;
            line(cos(a)*323,sin(a)*323,cos(a)*s,sin(a)*s,4.);
        }
    }
    CGContextRotateCTM(c,-.49);
    hue(0xffad43);CGContextAddArc(c,0,0,282,-1.23,4.37,0);
    CGContextSetLineWidth(c,pixels<64?42:25);CGContextStrokePath(c);
    for(double d:{-1.,1.}){
        hue(0xec9736);face({{d*47,-531},{d*33,-231},{d*51,-229},{d*108,-531}});
        hue(0xffc054);face({{d*157,-551},{d*119,-106},{d*132,-105},{d*213,-551}});
    }
    for(int layer=0;layer<2;layer++){
        CGContextSaveGState(c);
        CGContextTranslateCTM(c,0,layer?0.:-15.);
        hue(layer?0xf9f4e3:0x082533);
        for(int j=0;j<2;j++){
            CGContextScaleCTM(c,-1,1);
            face({{-1,258},{22,235},{39,193},{44,91},{255,-26},{264,-70},{40,-41},{25,-168},
                  {101,-213},{102,-245},{19,-229},{0,-245},{-1,-245}});
            for(int k=0;k<2;k++){
                double x=98+k*75,y=9-k*34;
                auto p=CGPathCreateWithRoundedRect(CGRectMake(x,y,27,73),10,10,nullptr);
                CGContextAddPath(c,p);CGContextFillPath(c);CGPathRelease(p);
            }
        }
        CGContextRestoreGState(c);
    }
    hue(0xacc5c8,.83);face({{0,242},{23,212},{42,123},{41,-36},{23,-166},{0,-236}});
    hue(0x113844);face({{-29,177},{-14,194},{14,194},{29,177},{24,166},{-24,166}});
    hue(0xf19a37);face({{-34,-81},{34,-81},{32,-103},{-32,-103}});
    auto im=CGBitmapContextCreateImage(c);
    auto url=CFURLCreateFromFileSystemRepresentation(nullptr,(const UInt8*)path,strlen(path),false);
    auto out=CGImageDestinationCreateWithURL(url,CFSTR("public.png"),1,nullptr);
    CGImageDestinationAddImage(out,im,nullptr);CGImageDestinationFinalize(out);
    CFRelease(out);CFRelease(url);CGImageRelease(im);CGPathRelease(square);
    CGContextRelease(c);CGColorSpaceRelease(rgb);
}
int main(){
    for(int dim:{16,32,128,256,512})for(int scale:{1,2}){
        char file[128];
        snprintf(file,sizeof(file),"Saved/Breakwater.iconset/icon_%dx%d%s.png",dim,dim,scale==1?"":"@2x");
        icon(dim*scale,file);
    }
}
