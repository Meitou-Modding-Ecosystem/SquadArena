using System.Diagnostics;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;

namespace SquadRating;

/// <summary>
/// A client of Meitou's agent control channel (engine docs/agent-playtest.md "The control channel"): a loopback TCP socket the game opens with
/// <c>--control-port</c>. A command is the line <c>&lt;id&gt; &lt;console command&gt;</c>; its reply is the JSON line carrying the same id. Broadcast lines
/// (<c>event</c>) and replies to other ids are skipped. The connection is opened on the first command and opened again after it drops.
/// </summary>
sealed class ControlChannel(int port) : IDisposable
{
    /// <summary>
    /// The game's control port on 127.0.0.1.
    /// </summary>
    public int Port { get; } = port;

    /// <summary>
    /// The last id used; ids only grow.
    /// </summary>
    long _lastId;

    /// <summary>
    /// The open connection, or null before the first command and after a drop.
    /// </summary>
    TcpClient? _client;

    /// <summary>
    /// The connection's reader.
    /// </summary>
    StreamReader? _reader;

    /// <summary>
    /// A free port on 127.0.0.1 for a game about to start.
    /// </summary>
    public static int FreePort()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        int port = ((IPEndPoint)listener.LocalEndpoint).Port;
        listener.Stop();
        return port;
    }

    /// <summary>
    /// Sends a command and returns its reply's <c>data</c>; throws <see cref="ChannelException"/> for an error reply or no reply in time.
    /// </summary>
    public JsonElement Send(string command, TimeSpan timeout)
    {
        long id = NextId();
        var elapsed = Stopwatch.StartNew();
        try
        {
            var stream = Connect(timeout);
            byte[] bytes = Encoding.UTF8.GetBytes($"{id} {command}\n");
            stream.Write(bytes);
            return AwaitReply(id, command, elapsed, timeout);
        }
        catch (Exception e) when (e is IOException or SocketException or ObjectDisposedException or AggregateException)
        {
            // A refused connect or a dropped read comes out of a task's Wait as an AggregateException.
            Drop();
            throw new ChannelException($"'{command}': {(e as AggregateException)?.InnerException?.Message ?? e.Message}");
        }
    }

    /// <summary>
    /// Whether the game answers a <c>state</c> within a few seconds.
    /// </summary>
    public bool Answers()
    {
        try
        {
            Send("state", TimeSpan.FromSeconds(3));
            return true;
        }
        catch (ChannelException)
        {
            return false;
        }
    }

    /// <summary>
    /// Closes the connection.
    /// </summary>
    public void Dispose() => Drop();

    /// <summary>
    /// The open connection's stream, connecting first when there is none.
    /// </summary>
    NetworkStream Connect(TimeSpan timeout)
    {
        if (_client is { Connected: true }) return _client.GetStream();

        Drop();
        var client = new TcpClient { NoDelay = true };
        try
        {
            if (!client.ConnectAsync(IPAddress.Loopback, Port).Wait(timeout)) throw new ChannelException($"no game listens on port {Port}");
        }
        catch
        {
            client.Dispose();
            throw;
        }

        _client = client;
        _reader = new StreamReader(client.GetStream(), Encoding.UTF8);
        return client.GetStream();
    }

    /// <summary>
    /// Forgets the connection, so the next command opens a new one.
    /// </summary>
    void Drop()
    {
        _reader?.Dispose();
        _client?.Dispose();
        _reader = null;
        _client = null;
    }

    /// <summary>
    /// A fresh id: the clock in ticks, kept above the last one.
    /// </summary>
    long NextId()
    {
        _lastId = Math.Max(_lastId + 1, DateTime.UtcNow.Ticks);
        return _lastId;
    }

    /// <summary>
    /// Reads lines until the reply of <paramref name="id"/> and returns its data.
    /// </summary>
    JsonElement AwaitReply(long id, string command, Stopwatch elapsed, TimeSpan timeout)
    {
        while (true)
        {
            var left = timeout - elapsed.Elapsed;
            if (left <= TimeSpan.Zero) break;

            var read = _reader!.ReadLineAsync();
            if (!read.Wait(left))
            {
                // A reader with a read still pending can't be used again: the next command reconnects.
                Drop();
                break;
            }

            if (read.Result is not { } line) throw new IOException("the game closed the connection");
            if (ReplyId(line) == id) return Data(line, command);
        }

        throw new ChannelException($"no reply to '{command}' within {timeout.TotalSeconds:0} s");
    }

    /// <summary>
    /// A reply line's numeric id, or null for a broadcast, another kind of id or a line that is not JSON.
    /// </summary>
    internal static long? ReplyId(string line)
    {
        try
        {
            using var doc = JsonDocument.Parse(line);
            var root = doc.RootElement;
            if (root.ValueKind != JsonValueKind.Object || !root.TryGetProperty("id", out var id)) return null;

            return id.ValueKind == JsonValueKind.Number && id.TryGetInt64(out long n) ? n : null;
        }
        catch (JsonException)
        {
            return null;
        }
    }

    /// <summary>
    /// A reply's data; throws for an error reply.
    /// </summary>
    internal static JsonElement Data(string line, string command)
    {
        using var doc = JsonDocument.Parse(line);
        var root = doc.RootElement;
        if (!root.GetProperty("ok").GetBoolean())
            throw new ChannelException($"'{command}': {(root.TryGetProperty("error", out var e) ? e.GetString() : "refused")}");

        return root.TryGetProperty("data", out var data) ? data.Clone() : default;
    }
}

/// <summary>
/// The control channel refused a command or did not answer.
/// </summary>
sealed class ChannelException(string message) : Exception(message);
