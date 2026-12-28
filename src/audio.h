// Son : musiques lues en continu depuis data/musique/*.ogg, bruitages depuis data/sons.
#pragma once
#include <string>
struct AudioVol { float master = .8f, music = .7f, sfx = .85f, voice = .7f, pas = .5f; };
bool audioInit(const std::string& data, bool device = true); void audioQuit();
void audioVolumes(const AudioVol& v);
void musicPlay(const std::string& id, float fade = 1.f); // titre terre mars chine nevada grotte tour combat boss final victoire souvenir fin
void sfx(const std::string& id, float vol = 1, float pitch = 1);
