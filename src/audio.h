// Son : musiques composées en partitions et jouées par un petit synthétiseur, bruitages fabriqués par le code.
#pragma once
#include <string>
#include <vector>
struct AudioVol { float master = .8f, music = .7f, sfx = .85f, voice = .7f; };
bool audioInit(bool device = true); void audioQuit();
void audioVolumes(const AudioVol& v);
void musicPlay(const std::string& id, float fade = 1.f); // titre terre mars chine nevada combat boss victoire final fin
void sfx(const std::string& id, float vol = 1, float pitch = 1);
std::vector<float> renderSong(const std::string& id); // stéréo 44,1 kHz (outil et tests)
std::vector<std::string> songIds();
