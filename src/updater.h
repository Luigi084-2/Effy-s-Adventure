// Mises à jour automatiques depuis les publications (Releases) du dépôt GitHub.
#pragma once
#include "app.h"
#include <thread>
#include <atomic>
#include <mutex>
struct Release { std::string tag, notes, page, asset, url, sha; long long size = 0; };
bool parseRelease(const std::string& json, int platform, Release& r); // 0 Windows, 1 deb, 2 rpm, 3 autre
int compareVersions(const std::string& a, const std::string& b);
std::string sha256File(const std::string& path);
int currentPlatform();
struct Updater { enum St { Idle, Checking, Found, None, Error, Loading, Ready }; std::atomic<int> st{Idle}; std::atomic<bool> silent{true}; Release rel; std::string err, file; std::thread th; std::atomic<bool> cancel{false}; std::atomic<int> pct{0}; bool shown = false; ~Updater(); void check(bool silentCheck); void download(const std::string& dir); bool install(App& a); void poll(App& a); };
Screen* newUpdateScreen(App& a);
