// How late a Mac wakes a program that sleeps for 12 ms, by how it sleeps and how it was started. It is a tool, not in the package.
//   clang++ -std=c++20 -fobjc-arc -framework Cocoa wakes.mm -o wakes && ./wakes [window|hidden]
// `window` shows one, as the game does; `hidden` puts it away again, which lets the system slow a program down.
#import <Cocoa/Cocoa.h>

#include <mach/mach.h>
#include <mach/mach_time.h>
#include <mach/task_policy.h>
#include <pthread.h>
#include <sys/event.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>

#include <algorithm>
#include <cstdio>
#include <functional>
#include <string>
#include <thread>
#include <vector>

static double Milliseconds()
{
	return static_cast<double>(clock_gettime_nsec_np(CLOCK_UPTIME_RAW)) / 1e6;
}

static void Kqueue(const unsigned flags)
{
	static const int queue = kqueue();
	struct kevent64_s timer, fired;
	EV_SET64(&timer, 1, EVFILT_TIMER, EV_ADD | EV_ONESHOT, NOTE_NSECONDS | flags, 12'000'000, 0, 0, 0);
	kevent64(queue, &timer, 1, &fired, 1, 0, nullptr);
}

static void Nanosleep()
{
	const timespec time{0, 12'000'000};
	nanosleep(&time, nullptr);
}

static void MachWait()
{
	static mach_timebase_info_data_t unit;
	mach_timebase_info(&unit);
	mach_wait_until(mach_absolute_time() + 12'000'000ull * unit.denom / unit.numer);
}

static void Measure(const char* const start, const char* const name, const std::function<void()>& sleep)
{
	std::vector<double> took;
	for (int i = 0; i < 40; i++)
	{
		const double before = Milliseconds();
		sleep();
		took.push_back(Milliseconds() - before);
		while (Milliseconds() < before + took.back() + 2.0) // some work, as a frame has
		{
		}
	}
	std::ranges::sort(took);
	std::printf("%s, %s: median %.1f ms, longest %.1f\n", start, name, took[took.size() / 2], took.back());
}

static void MeasureAll(const char* const start)
{
	task_category_policy category{};
	mach_msg_type_number_t count = TASK_CATEGORY_POLICY_COUNT;
	boolean_t only_default = false;
	task_policy_get(mach_task_self(), TASK_CATEGORY_POLICY, reinterpret_cast<task_policy_t>(&category), &count, &only_default);
	unsigned long long turns = 0;
	for (const double end = Milliseconds() + 200.0; Milliseconds() < end;)
		turns++;
	std::printf("%s: role %d, nice %d, background %d, occluded %d, %llu turns in 0.2 s\n", start, category.role, getpriority(PRIO_PROCESS, 0),
		getpriority(PRIO_DARWIN_PROCESS, 0), NSApp ? !(NSApp.occlusionState & NSApplicationOcclusionStateVisible) : -1, turns);

	Measure(start, "nanosleep", Nanosleep);
	Measure(start, "mach_wait_until", MachWait);
	Measure(start, "kqueue", [] { Kqueue(0); });
	Measure(start, "kqueue, critical", [] { Kqueue(NOTE_CRITICAL); });
	pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE, 0);
	Measure(start, "nanosleep, interactive thread", Nanosleep);
	@autoreleasepool
	{
		const id<NSObject> activity = [NSProcessInfo.processInfo beginActivityWithOptions:NSActivityUserInitiated | NSActivityLatencyCritical
																					reason:@"measuring"];
		Measure(start, "nanosleep, activity", Nanosleep);
		[NSProcessInfo.processInfo endActivity:activity];
	}
	std::fflush(stdout);
}

int main(int argc, char** argv)
{
	const std::string how = argc > 1 ? argv[1] : "none";
	const std::string start = argc > 2 ? argv[2] : how;
	if (how == "none")
	{
		std::thread([&] { MeasureAll(start.c_str()); }).join();
		return 0;
	}

	@autoreleasepool
	{
		[NSApplication sharedApplication];
		[NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
		NSWindow* const window = [[NSWindow alloc] initWithContentRect:NSMakeRect(100, 100, 640, 480)
															 styleMask:NSWindowStyleMaskTitled
															   backing:NSBackingStoreBuffered
																 defer:NO];
		[window makeKeyAndOrderFront:nil];
		[NSApp activateIgnoringOtherApps:YES];
		if (how == "hidden")
			dispatch_after(dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC), dispatch_get_main_queue(), ^{ [NSApp hide:nil]; });
		std::thread([&] {
			sleep(how == "hidden" ? 45 : 5); // the system waits a while before it slows a hidden program down
			MeasureAll(start.c_str());
			std::_Exit(0);
		}).detach();
		[NSApp run];
	}
}
